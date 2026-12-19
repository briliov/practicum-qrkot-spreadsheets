"""Main API router combining all application endpoint routers."""

from fastapi import APIRouter

from app.api.endpoints import (
    charity_projects_router,
    donations_router,
    user_router,
    yandex_api_router,
)

main_router = APIRouter()
main_router.include_router(
    charity_projects_router,
    prefix='/charity_project',
    tags=['charity_projects'],
)
main_router.include_router(
    donations_router,
    prefix='/donation',
    tags=['donations'],
)

main_router.include_router(user_router)

main_router.include_router(
    yandex_api_router,
    prefix='/yandex',
    tags=['Yandex Disk'],
)
