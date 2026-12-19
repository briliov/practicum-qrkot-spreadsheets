"""API endpoint routers package."""

from app.api.endpoints.charity_projects import (
    router as charity_projects_router,
)
from app.api.endpoints.donations import router as donations_router
from app.api.endpoints.user import router as user_router
from app.api.endpoints.yandex_api import router as yandex_api_router

__all__ = (
    'charity_projects_router',
    'donations_router',
    'user_router',
    'yandex_api_router',
)
