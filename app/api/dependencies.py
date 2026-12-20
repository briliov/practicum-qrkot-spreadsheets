"""Reusable API dependencies."""

from typing import Annotated

from fastapi import Depends

from app.core.user import current_superuser, current_user
from app.models.user import User

CurrentUser = Annotated[User, Depends(current_user)]
CurrentSuperUser = Annotated[User, Depends(current_superuser)]
