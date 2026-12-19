"""CRUD operations for the Donation model."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDInvestmentsBase
from app.models.donation import Donation
from app.models.user import User


class CRUDDonation(CRUDInvestmentsBase[Donation]):
    """CRUD operations for the Donation model."""

    async def get_multi_by_user(
        self,
        session: AsyncSession,
        user: User,
    ) -> list[Donation]:
        """Retrieve all donations created by the given user."""
        db_objs = await session.execute(
            select(self.model).where(self.model.user_id == user.id),
        )
        return list(db_objs.scalars().all())


donation_crud: CRUDDonation = CRUDDonation(Donation)
