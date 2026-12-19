"""User database model."""

from typing import TYPE_CHECKING

from fastapi_users_db_sqlalchemy import SQLAlchemyBaseUserTable
from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

if TYPE_CHECKING:
    from app.models.donation import Donation


class User(SQLAlchemyBaseUserTable[int], Base):
    """Database model representing an application user."""

    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # type: ignore
    donations: Mapped[list['Donation']] = relationship(back_populates='user')
