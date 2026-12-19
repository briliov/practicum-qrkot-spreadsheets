"""SQLAlchemy model for charity project."""

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.core.constants import (
    PROJECT_DESCRIPTION_MIN_LENGTH,
    PROJECT_NAME_MAX_LENGTH,
    PROJECT_NAME_MIN_LENGTH,
)
from app.models.base import InvestmentBase


class CharityProject(InvestmentBase):
    """Database model representing a charity project."""

    name: Mapped[str] = mapped_column(
        String(PROJECT_NAME_MAX_LENGTH),
        unique=True,
        nullable=False,
    )
    description: Mapped[str] = mapped_column(Text)

    @validates('name')
    def validate_name_length(self, key: str, value: str) -> str:
        """Validate name length."""
        if not isinstance(value, str):
            raise TypeError('Name must be a string')
        cleaned: str = value.strip()
        if not (
            PROJECT_NAME_MIN_LENGTH <= len(cleaned) <= PROJECT_NAME_MAX_LENGTH
        ):
            raise ValueError(
                f'Name length must be in range from '
                f'{PROJECT_NAME_MIN_LENGTH} to {PROJECT_NAME_MAX_LENGTH} '
                f'characters',
            )

        return cleaned

    @validates('description')
    def validate_description_length(self, key: str, value: str) -> str:
        """Validate description length."""
        if not isinstance(value, str):
            raise TypeError('Description must be a string')
        cleaned: str = value.strip()
        if len(cleaned) < PROJECT_DESCRIPTION_MIN_LENGTH:
            raise ValueError(
                f'Description must be at least '
                f'{PROJECT_DESCRIPTION_MIN_LENGTH} characters long',
            )

        return cleaned

    def __repr__(self) -> str:
        """Return a string representation of the CharityProject."""
        return f'{self.name}'
