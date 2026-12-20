"""Database initialization utilities and first superuser setup."""

import contextlib

from fastapi_users.exceptions import UserAlreadyExists
from pydantic import EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.db import get_async_session
from app.core.user import get_user_db, get_user_manager
from app.schemas.user import UserCreate

get_async_session_context = contextlib.asynccontextmanager(get_async_session)
get_user_db_context = contextlib.asynccontextmanager(get_user_db)
get_user_manager_context = contextlib.asynccontextmanager(get_user_manager)


async def create_user(
    email: EmailStr,
    password: str,
    is_superuser: bool = False,
    session: AsyncSession | None = None,
) -> None:
    """Create a new user in the database if they do not exist."""
    session_cm = (
        contextlib.nullcontext(session)
        if session is not None
        else get_async_session_context()
    )
    try:
        async with (
            session_cm as active_session,
            get_user_db_context(active_session) as user_db,
            get_user_manager_context(user_db) as user_manager,
        ):
            await user_manager.create(
                UserCreate(
                    email=email,
                    password=password,
                    is_superuser=is_superuser,
                ),
            )
    except UserAlreadyExists:
        pass


async def create_first_superuser(
    session: AsyncSession | None = None,
) -> None:
    """Create the initial superuser using credentials from settings."""
    if (
        settings.first_superuser_email is not None
        and settings.first_superuser_password is not None
    ):
        await create_user(
            email=settings.first_superuser_email,
            password=settings.first_superuser_password,
            is_superuser=True,
            session=session,
        )
