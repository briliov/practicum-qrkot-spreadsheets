"""API validation functions."""

from http import HTTPStatus

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import CRUDBase, charity_project_crud
from app.models import CharityProject, CommonMixin


async def _get_object_or_404[ModelType: CommonMixin](
    crud: CRUDBase[ModelType],
    obj_id: int,
    session: AsyncSession,
    detail: str,
) -> ModelType:
    """Return an object from the database by ID or throw a 404 error."""
    db_obj = await crud.get(obj_id, session)
    if db_obj is None:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail=detail,
        )
    return db_obj


async def check_charity_project_exists(
    charity_project_id: int,
    session: AsyncSession,
) -> CharityProject:
    """Return a charity project by ID or raise a 404 error if not found."""
    return await _get_object_or_404(
        crud=charity_project_crud,
        obj_id=charity_project_id,
        session=session,
        detail='Charity project not found!',
    )


async def check_charity_project_name_duplicate(
    charity_project_new_name: str,
    session: AsyncSession,
    exclude_charity_project_id: int | None = None,
) -> None:
    """Check if a charity project with the given name already exists."""
    charity_project_id = (
        await charity_project_crud.get_charity_project_id_by_name(
            charity_project_new_name, session,
        )
    )
    if (
        charity_project_id is not None
        and charity_project_id != exclude_charity_project_id
    ):
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='A charity project with that name already exists!',
        )


def check_charity_project_amount_not_less_invested(
    new_full_amount: int,
    charity_project_db: CharityProject,
) -> None:
    """Check that the new full amount is not less than the invested amount."""
    if charity_project_db.invested_amount > new_full_amount:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='Full amount cannot be less than invested amount!',
        )


def check_charity_project_is_closed(
    charity_project_db: CharityProject,
) -> None:
    """Check that the charity project is not closed."""
    if charity_project_db.fully_invested:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='Closed charity project cannot be edited!',
        )


def check_charity_project_investments_exists(
    charity_project_db: CharityProject,
) -> None:
    """Check that the charity project has no invested funds before deletion."""
    if charity_project_db.invested_amount:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST,
            detail='A charity project with invested funds cannot be deleted!',
        )
