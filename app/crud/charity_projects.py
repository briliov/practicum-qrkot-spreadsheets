"""CRUD operations for the Charity Projects model."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDInvestmentsBase
from app.models import CharityProject


class CRUDCharityProject(CRUDInvestmentsBase[CharityProject]):
    """CRUD operations for the Charity project model."""

    async def get_charity_project_id_by_name(
        self,
        charity_project_name: str,
        session: AsyncSession,
    ) -> int | None:
        """Return a charity project ID by its name if it exists."""
        db_charity_project_name = await session.execute(
            select(self.model.id).where(
                self.model.name == charity_project_name
            )
        )
        return db_charity_project_name.scalars().first()


charity_project_crud: CRUDCharityProject = CRUDCharityProject(CharityProject)
