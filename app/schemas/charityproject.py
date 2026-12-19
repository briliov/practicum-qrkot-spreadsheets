"""Pydantic schemas for validating and serializing charity project data."""

from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    PositiveInt,
    StringConstraints,
    model_validator,
)

from app.core.constants import (
    PROJECT_DESCRIPTION_MIN_LENGTH,
    PROJECT_NAME_MAX_LENGTH,
    PROJECT_NAME_MIN_LENGTH,
)
from app.schemas.base import InvestmentDBMixin

StrippedStr = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=PROJECT_NAME_MIN_LENGTH,
        max_length=PROJECT_NAME_MAX_LENGTH,
    ),
]
NonEmptyStrippedStr = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=PROJECT_DESCRIPTION_MIN_LENGTH,
    ),
]


class CharityProjectCreate(BaseModel):
    """Schema for validating incoming data when creating a Charity Project."""

    name: StrippedStr
    description: NonEmptyStrippedStr
    full_amount: PositiveInt

    model_config = ConfigDict(extra='forbid')


class CharityProjectUpdate(BaseModel):
    """Schema for validating incoming data when updating a Charity Project."""

    name: StrippedStr | None = None
    description: NonEmptyStrippedStr | None = None
    full_amount: PositiveInt | None = None

    model_config = ConfigDict(extra='forbid')

    @model_validator(mode='before')
    @classmethod
    def forbid_nulls(cls, data: object) -> object:
        """Reject any explicitly passed null fields in incoming payload."""
        if isinstance(data, dict) and None in data.values():
            raise ValueError('Null values are not allowed')
        return data


class CharityProjectDB(CharityProjectCreate, InvestmentDBMixin):
    """Schema for returning CharityProject data from the database."""
