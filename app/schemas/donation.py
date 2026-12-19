"""Pydantic schemas for validating and serializing donation data."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, PositiveInt

from app.schemas.base import InvestmentDBMixin


class DonationBase(BaseModel):
    """Base schema for a donations with common optional fields."""

    full_amount: PositiveInt
    comment: str | None = None

    model_config = ConfigDict(extra='forbid')


class DonationCreate(DonationBase):
    """Schema for validating incoming data when creating a Donation."""


class DonationDB(DonationBase):
    """Schema for returning short Donation data from the database."""

    id: int
    create_date: datetime

    model_config = ConfigDict(extra='forbid', from_attributes=True)


class DonationFullInfoDB(DonationBase, InvestmentDBMixin):
    """Schema for serializing full Donation data from the database."""

    user_id: int | None = None
