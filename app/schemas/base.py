"""Base Pydantic schemas with common database fields."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class InvestmentDBMixin(BaseModel):
    """Mixin schema with common fields for invested database objects."""

    id: int
    create_date: datetime
    invested_amount: int
    fully_invested: bool
    close_date: datetime | None = None

    model_config = ConfigDict(extra='forbid', from_attributes=True)
