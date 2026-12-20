"""Abstract base model with common investment fields."""

from datetime import UTC, datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, CommonMixin


def utc_now() -> datetime:
    """Return current naive UTC datetime."""
    return datetime.now(UTC).replace(tzinfo=None)


class InvestmentBase(CommonMixin, Base):
    """Abstract base model for financial investment entities."""

    __abstract__ = True
    __table_args__ = (
        CheckConstraint(
            'full_amount > 0',
            name='check_full_amount_positive',
        ),
        CheckConstraint(
            'invested_amount >= 0 AND invested_amount <= full_amount',
            name='check_invested_amount_range',
        ),
    )

    full_amount: Mapped[int] = mapped_column(Integer)
    invested_amount: Mapped[int] = mapped_column(Integer, default=0)
    fully_invested: Mapped[bool] = mapped_column(Boolean, default=False)
    create_date: Mapped[datetime] = mapped_column(
        DateTime,
        default=utc_now,
    )
    close_date: Mapped[datetime | None] = mapped_column(DateTime)
