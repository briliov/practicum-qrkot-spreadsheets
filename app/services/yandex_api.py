"""Service layer for generating Excel reports and uploading to Yandex Disk."""

import asyncio
from datetime import datetime, timedelta
import io
from uuid import uuid4

import xlsxwriter

from app.core.config import settings
from app.core.exceptions import ReportBuildError
from app.core.yandex_client import YandexDiskClient
from app.models.charity_project import CharityProject

HEADERS_ROW_INDEX: int = 1
DATA_START_ROW_INDEX: int = 2
PROJECT_NAME_COL_WIDTH: int = 30
COLLECT_TIME_COL_WIDTH: int = 20
DESCRIPTION_COL_WIDTH: int = 50
TITLE_FONT_SIZE: int = 14
HEADER_BG_COLOR: str = '#D9E1F2'

BASE_CELL_FORMAT: dict[str, object] = {
    'border': 1,
    'valign': 'vcenter',
    'align': 'left',
}


def format_time_delta(delta: timedelta) -> str:
    """Format timedelta into days and hours, or hours and minutes."""
    days = delta.days
    hours, remainder = divmod(delta.seconds, 3600)
    minutes = remainder // 60
    return f'{days} дн. {hours} ч.' if days else f'{hours} ч. {minutes} мин.'


def _build_excel_report(
    close_projects: list[CharityProject],
    report_timestamp: str,
) -> bytes:
    """Build an in-memory Excel workbook with closed projects report."""
    output: io.BytesIO = io.BytesIO()
    workbook: xlsxwriter.Workbook = xlsxwriter.Workbook(
        output,
        {'in_memory': True},
    )

    try:
        worksheet = workbook.add_worksheet('Отчет')

        title_format = workbook.add_format(
            {
                **BASE_CELL_FORMAT,
                'bold': True,
                'font_size': TITLE_FONT_SIZE,
                'align': 'center',
            },
        )
        header_format = workbook.add_format(
            {
                **BASE_CELL_FORMAT,
                'bold': True,
                'bg_color': HEADER_BG_COLOR,
                'align': 'center',
            },
        )
        cell_format = workbook.add_format(
            {
                **BASE_CELL_FORMAT,
                'text_wrap': True,
            },
        )
        total_format = workbook.add_format(
            {
                **BASE_CELL_FORMAT,
                'bold': True,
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
            worksheet.write_string(
                HEADERS_ROW_INDEX,
                col,
                header,
                header_format,
            )

        for row, project in enumerate(
            close_projects,
            start=DATA_START_ROW_INDEX,
        ):
            if project.close_date is None:
                raise ReportBuildError(
                    f'Project {project.name!r} has no close_date.',
                )

            collect_time: str = format_time_delta(
                project.close_date - project.create_date,
            )
            worksheet.write_string(row, 0, project.name, cell_format)
            worksheet.write_string(row, 1, collect_time, cell_format)
            worksheet.write_string(row, 2, project.description, cell_format)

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
    except ReportBuildError:
        raise
    except Exception as exc:
        raise ReportBuildError('Failed to build Excel report.') from exc
    finally:
        workbook.close()

    output.seek(0)
    return output.getvalue()


async def create_simple_report(
    close_projects: list[CharityProject],
    yandex_client: YandexDiskClient,
) -> str:
    """Generate an Excel report in memory and upload it to Yandex Disk."""
    now_date_time: str = datetime.now().strftime(settings.report_format)
    safe_title: str = (
        f'Отчет_{now_date_time}'.replace(':', '-')
        .replace('/', '-')
        .replace(' ', '_')
    )
    filename: str = f'{safe_title}_{uuid4().hex[:8]}.xlsx'

    report_bytes: bytes = await asyncio.to_thread(
        _build_excel_report,
        close_projects,
        now_date_time,
    )

    return await yandex_client.upload_report(
        filename=filename,
        content=report_bytes,
    )
