"""API endpoints for managing Donations."""

from fastapi import APIRouter, Depends

from app.api.dependencies import CurrentUser
from app.core.db import SessionDep
from app.core.user import current_superuser
from app.crud import charity_project_crud, donation_crud
from app.models.donation import Donation
from app.schemas import DonationCreate, DonationDB, DonationFullInfoDB
from app.services.investments import invest_funds

router = APIRouter()


@router.get(
    '/',
    response_model=list[DonationFullInfoDB],
    response_model_exclude_none=True,
    summary='Get All Donations',
    description='Показать список всех пожертвований.',
    dependencies=[Depends(current_superuser)],
)
async def get_all_donations(
    session: SessionDep,
) -> list[Donation]:
    """Return a list of all existing donations."""
    return await donation_crud.get_multi(session=session)


@router.get(
    '/my',
    response_model=list[DonationDB],
    response_model_exclude_none=True,
    summary='Get User Donations',
    description=(
        'Показать список пожертвований пользователя, выполняющего запрос .'
        '\n\nТолько для зарегистрированных пользователей.'
    ),
)
async def get_my_donations(
    session: SessionDep,
    user: CurrentUser,
) -> list[Donation]:
    """Return a list of user all existing donations."""
    return await donation_crud.get_multi_by_user(session=session, user=user)


@router.post(
    '/',
    response_model=DonationDB,
    response_model_exclude_none=True,
    summary='Create Donation',
    description='Создать пожертвование.',
)
async def create_new_donation(
    donation: DonationCreate,
    session: SessionDep,
    user: CurrentUser,
) -> Donation:
    """Create a new donation."""
    donation_data = donation.model_dump()
    donation_data['user_id'] = user.id
    new_donation = await donation_crud.create(
        obj_in_data=donation_data,
        session=session,
    )
    open_projects = await charity_project_crud.get_not_fully_invested_items(
        session=session,
    )
    modified_entities = invest_funds(
        target=new_donation,
        sources=open_projects,
    )
    session.add_all(modified_entities)
    await session.commit()
    await session.refresh(new_donation)
    return new_donation
