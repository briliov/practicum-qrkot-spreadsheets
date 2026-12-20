"""CRUD operations for the Charity Projects model."""

from sqlalchemy import func, select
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
                self.model.name == charity_project_name,
            ),
        )
        return db_charity_project_name.scalars().first()

    async def get_projects_by_completion_rate(
        self,
        session: AsyncSession,
    ) -> list[CharityProject]:
        """Return closed projects sorted by completion speed."""
        closed_charity_projects = await session.execute(
            select(self.model)
            .where(
                self.model.fully_invested.is_(True),
                self.model.close_date.is_not(None),
            )
            .order_by(
                func.julianday(self.model.close_date)
                - func.julianday(self.model.create_date),
            ),
        )
        return list(closed_charity_projects.scalars().all())


charity_project_crud: CRUDCharityProject = CRUDCharityProject(CharityProject)
