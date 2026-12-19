"""Service layer for generating Excel reports and uploading to Yandex Disk."""

from datetime import datetime, timedelta
import io

import pandas as pd
import xlsxwriter

from app.core.config import settings
from app.core.yandex_client import DEFAULT_REPORTS_FOLDER, YandexDiskClient
from app.models.charity_project import CharityProject

HEADERS_ROW_INDEX: int = 1
DATA_START_ROW_INDEX: int = 2
PROJECT_NAME_COL_WIDTH: int = 30
COLLECT_TIME_COL_WIDTH: int = 20
DESCRIPTION_COL_WIDTH: int = 50
HEADER_BG_COLOR: str = '#2F75B5'


def format_time_delta(delta: timedelta) -> str:
    """Format timedelta into days and hours, or hours and minutes."""
    days, hours, minutes = pd.Timedelta(delta).components[:3]
    return f'{days} дн. {hours} ч.' if days else f'{hours} ч. {minutes} мин.'


async def prepare_report_upload(
    yandex_client: YandexDiskClient,
    now_date_time: str,
    folder: str = DEFAULT_REPORTS_FOLDER,
) -> tuple[str, str]:
    """Request an upload slot on Yandex Disk for a timestamped Excel report."""
    safe_filename: str = f'Отчет_{now_date_time}'.replace(':', '-').replace(
        ' ',
        '_',
    )
    upload_url, file_path = await yandex_client.create_excel_file(
        safe_filename,
        folder=folder,
    )
    return upload_url, file_path


async def publish_report(
    file_path: str,
    yandex_client: YandexDiskClient,
) -> str:
    """Publish the uploaded file on Yandex Disk and return its public URL."""
    return await yandex_client.publish_file(file_path)


def _build_excel_report(
    close_projects: list[CharityProject],
    report_timestamp: str,
) -> bytes:
    """Build an in-memory Excel workbook with closed projects report."""
    output: io.BytesIO = io.BytesIO()
    workbook: xlsxwriter.Workbook = xlsxwriter.Workbook(output)
    worksheet = workbook.add_worksheet('Отчет')

    title_format = workbook.add_format(
        {
            'bold': True,
            'font_size': 14,
            'align': 'left',
            'valign': 'vcenter',
        },
    )
    header_format = workbook.add_format(
        {
            'bold': True,
            'font_color': '#FFFFFF',
            'bg_color': HEADER_BG_COLOR,
            'align': 'left',
            'valign': 'vcenter',
            'border': 1,
        },
    )
    cell_format = workbook.add_format(
        {
            'align': 'left',
            'valign': 'vcenter',
            'border': 1,
        },
    )
    total_format = workbook.add_format(
        {
            'bold': True,
            'align': 'left',
            'valign': 'vcenter',
            'border': 1,
        },
    )

    worksheet.merge_range(
        0,
        0,
        0,
        2,
        f'Отчёт от {report_timestamp}',
        title_format,
    )

    headers: list[str] = ['Название проекта', 'Время сбора', 'Описание']
    for col, header in enumerate(headers):
        worksheet.write(HEADERS_ROW_INDEX, col, header, header_format)

    for row, project in enumerate(close_projects, start=DATA_START_ROW_INDEX):
        if project.close_date is None:
            raise ValueError(
                f'Project {project.name!r} has no close_date.',
            )

        collect_time: str = format_time_delta(
            project.close_date - project.create_date,
        )
        worksheet.write(row, 0, project.name, cell_format)
        worksheet.write(row, 1, collect_time, cell_format)
        worksheet.write(row, 2, project.description, cell_format)

    worksheet.set_column(0, 0, PROJECT_NAME_COL_WIDTH)
    worksheet.set_column(1, 1, COLLECT_TIME_COL_WIDTH)
    worksheet.set_column(2, 2, DESCRIPTION_COL_WIDTH)

    total_row: int = len(close_projects) + DATA_START_ROW_INDEX
    worksheet.merge_range(
        total_row,
        0,
        total_row,
        2,
        f'Всего проектов: {len(close_projects)}',
        total_format,
    )

    workbook.close()
    output.seek(0)
    return output.getvalue()


async def create_simple_report(
    close_projects: list[CharityProject],
    yandex_client: YandexDiskClient,
) -> str:
    """Generate an Excel report in memory and upload it to Yandex Disk."""
    now_date_time: str = datetime.now().strftime(settings.report_format)

    upload_url, file_path = await prepare_report_upload(
        yandex_client=yandex_client,
        now_date_time=now_date_time,
        folder=DEFAULT_REPORTS_FOLDER,
    )

    report_bytes: bytes = _build_excel_report(close_projects, now_date_time)

    await yandex_client.upload_file(upload_url, report_bytes)

    return await publish_report(
        file_path=file_path,
        yandex_client=yandex_client,
    )
