"""API endpoints for managing charity project."""

from fastapi import APIRouter, Depends

from app.api.validators import (
    check_charity_project_amount_not_less_invested,
    check_charity_project_exists,
    check_charity_project_investments_exists,
    check_charity_project_is_closed,
    check_charity_project_name_duplicate,
)
from app.core.db import SessionDep
from app.core.user import current_superuser
from app.crud import charity_project_crud, donation_crud
from app.models import CharityProject
from app.schemas import (
    CharityProjectCreate,
    CharityProjectDB,
    CharityProjectUpdate,
)
from app.services import close_invested_entity, invest_funds

router = APIRouter()


@router.get(
    '/',
    response_model=list[CharityProjectDB],
    response_model_exclude_none=True,
    summary='Get All Charity Projects',
    description='Показать список всех целевых проектов.',
)
async def get_all_charity_projects(
    session: SessionDep,
) -> list[CharityProject]:
    """Return a list of all existing charity projects."""
    return await charity_project_crud.get_multi(session=session)


@router.post(
    '/',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    summary='Create Charity Project',
    description='Создать целевой проект.',
    dependencies=[Depends(current_superuser)],
)
async def create_new_charity_project(
    charity_project: CharityProjectCreate,
    session: SessionDep,
) -> CharityProject:
    """Create a new charity project and invest available open donations."""
    await check_charity_project_name_duplicate(
        charity_project_new_name=charity_project.name,
        session=session,
    )
    new_charity_project = await charity_project_crud.create(
        obj_in_data=charity_project.model_dump(),
        session=session,
    )
    open_donations = await donation_crud.get_not_fully_invested_items(
        session=session,
    )
    modified_entities = invest_funds(
        projects=[new_charity_project],
        donations=open_donations,
    )
    session.add_all(modified_entities)
    await session.commit()
    await session.refresh(new_charity_project)
    return new_charity_project


@router.patch(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    summary='Update Charity Project',
    description=(
        'Редактировать целевой проект.\n\n'
        'Закрытый проект нельзя редактировать; нельзя установить требуемую '
        'сумму меньше уже вложенной.'
    ),
    dependencies=[Depends(current_superuser)],
)
async def partially_update_charity_project(
    project_id: int,
    updated_charity_project_data: CharityProjectUpdate,
    session: SessionDep,
) -> CharityProject:
    """Update an existing charity project by ID."""
    charity_project_db = await check_charity_project_exists(
        charity_project_id=project_id,
        session=session,
    )

    check_charity_project_is_closed(charity_project_db)

    if updated_charity_project_data.full_amount:
        check_charity_project_amount_not_less_invested(
            updated_charity_project_data.full_amount,
            charity_project_db,
        )

    if updated_charity_project_data.name is not None:
        await check_charity_project_name_duplicate(
            charity_project_new_name=updated_charity_project_data.name,
            exclude_charity_project_id=charity_project_db.id,
            session=session,
        )

    updated_charity_project = await charity_project_crud.update(
        db_obj=charity_project_db,
        obj_in_data=updated_charity_project_data.model_dump(
            exclude_unset=True,
        ),
        session=session,
    )

    if (
        updated_charity_project.full_amount
        == updated_charity_project.invested_amount
    ):
        close_invested_entity(updated_charity_project)
    await session.commit()
    await session.refresh(updated_charity_project)

    return updated_charity_project


@router.delete(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    summary='Delete Charity Project',
    description=(
        'Удалить целевой проект.\n\n'
        'Нельзя удалить проект, в который уже были инвестированы средства.'
    ),
    dependencies=[Depends(current_superuser)],
)
async def remove_charity_project(
    project_id: int,
    session: SessionDep,
) -> CharityProject:
    """Delete an existing charity project by ID."""
    charity_project_db = await check_charity_project_exists(
        charity_project_id=project_id,
        session=session,
    )

    check_charity_project_is_closed(charity_project_db)
    check_charity_project_investments_exists(charity_project_db)

    deleted_charity_project = await charity_project_crud.remove(
        db_obj=charity_project_db,
        session=session,
    )
    await session.commit()
    return deleted_charity_project
