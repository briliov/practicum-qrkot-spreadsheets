"""Donation database model."""

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import InvestmentBase

if TYPE_CHECKING:
    from app.models.user import User


class Donation(InvestmentBase):
    """Database model representing a user donation."""

    comment: Mapped[str | None] = mapped_column(Text)
    user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey('user.id'),
        nullable=True,
    )
    user: Mapped['User | None'] = relationship(back_populates='donations')

    def __repr__(self) -> str:
        """Return a string representation of the donation."""
        return (
            f'Donation(id={self.id}, user_id={self.user_id}, '
            f'full_amount={self.full_amount})'
        )
