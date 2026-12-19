"""Base CRUD class for asynchronous SQLAlchemy database operations."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import CommonMixin
from app.models.base import InvestmentBase


class CRUDBase[ModelType: CommonMixin]:
    """Generic base class providing CRUD operations for SQLAlchemy models."""

    def __init__(self, model: type[ModelType]) -> None:
        """Initialize the CRUD instance with a specific SQLAlchemy model."""
        self.model = model

    async def get(
        self,
        obj_id: int,
        session: AsyncSession,
    ) -> ModelType | None:
        """Retrieve a single record from the database by its ID."""
        db_obj = await session.execute(
            select(self.model).where(self.model.id == obj_id),
        )
        return db_obj.scalars().first()

    async def get_multi(
        self,
        session: AsyncSession,
    ) -> list[ModelType]:
        """Retrieve all records of the model from the database."""
        db_objs = await session.execute(select(self.model))
        return list(db_objs.scalars().all())

    async def create(
        self,
        obj_in_data: dict[str, Any],
        session: AsyncSession,
    ) -> ModelType:
        """Create a new database record and flush it to the session."""
        db_obj = self.model(**obj_in_data)
        session.add(db_obj)
        await session.flush()
        return db_obj

    async def update(
        self,
        db_obj: ModelType,
        obj_in_data: dict[str, Any],
        session: AsyncSession,
    ) -> ModelType:
        """Update an existing database record and flush changes to session."""
        for field, value in obj_in_data.items():
            setattr(db_obj, field, value)
        session.add(db_obj)
        await session.flush()
        return db_obj

    async def remove(
        self,
        db_obj: ModelType,
        session: AsyncSession,
    ) -> ModelType:
        """Delete a record from the database and return the removed object."""
        await session.delete(db_obj)
        await session.commit()
        return db_obj


class CRUDInvestmentsBase[InvModelType: InvestmentBase](
    CRUDBase[InvModelType],
):
    """Base CRUD class for models supporting investment operations."""

    model: type[InvModelType]

    async def get_not_fully_invested_items(
        self,
        session: AsyncSession,
    ) -> list[InvModelType]:
        """Return all open objects ordered by creation date and ID."""
        db_objs = await session.execute(
            select(self.model)
            .where(self.model.fully_invested.is_(False))
            .order_by(self.model.create_date, self.model.id),
        )
        return list(db_objs.scalars().all())
