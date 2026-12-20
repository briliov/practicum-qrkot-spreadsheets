from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routers import main_router
from app.core.config import settings
from app.core.db import get_async_session
from app.core.init_db import create_first_superuser


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Create the initial superuser on application startup."""
    session_override = app.dependency_overrides.get(get_async_session)
    if session_override is not None:
        async for session in session_override():
            await create_first_superuser(session=session)
            break
    else:
        await create_first_superuser()
    yield


# Initialize FastAPI application with title and description from settings
app = FastAPI(
    title=settings.app_title,
    description=settings.app_description,
    lifespan=lifespan,
)
app.include_router(main_router)
