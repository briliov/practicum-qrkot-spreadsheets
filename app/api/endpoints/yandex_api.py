"""API endpoints for managing YandexAPI."""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.db import SessionDep
from app.core.exceptions import ReportError
from app.core.user import current_superuser
from app.core.yandex_client import YandexDiskClientDep
from app.crud import charity_project_crud
from app.services.yandex_disk import create_simple_report

router: APIRouter = APIRouter()
logger = logging.getLogger(__name__)


@router.post(
    '/',
    response_model=str,
    dependencies=[Depends(current_superuser)],
    summary='Создать Excel-отчёт на Яндекс Диске',
    description=(
        'Создаёт Excel-отчёт о закрытых благотворительных проектах фонда, '
        'отсортированных по длительности сбора средств (от самых быстрых '
        'к самым долгим), загружает файл в папку QRKot Reports на '
        'Яндекс.Диске и возвращает публичную ссылку на него.'
    ),
)
async def get_report(
    session: SessionDep,
    yandex_client: YandexDiskClientDep,
) -> str:
    """Generate an Excel report on Yandex Disk and return its URL."""
    close_projects = (
        await charity_project_crud.get_projects_by_completion_rate(
            session=session,
        )
    )

    if not close_projects:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='No closed projects found to generate a report.',
        )
    try:
        return await create_simple_report(
            close_projects=close_projects,
            yandex_client=yandex_client,
        )
    except ReportError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Failed to generate or upload report to Yandex Disk.',
        ) from exc
