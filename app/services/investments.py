"""Investment distribution service for projects and donations."""

from collections.abc import Iterator
from datetime import datetime

from app.models.base import InvestmentBase
from app.models.charity_project import CharityProject
from app.models.donation import Donation


def close_invested_entity(entity: InvestmentBase) -> None:
    """Mark an investment entity as fully invested and set its close date."""
    entity.invested_amount = entity.full_amount
    entity.fully_invested = True
    entity.close_date = datetime.now()


def _apply_transfer(
    entity: InvestmentBase,
    iterator: Iterator[InvestmentBase],
    transfer: int,
    modified_entities: set[InvestmentBase],
) -> InvestmentBase | None:
    """Apply transfer to entity, track modification, and advance iterator."""
    entity.invested_amount += transfer
    modified_entities.add(entity)
    if entity.invested_amount == entity.full_amount:
        close_invested_entity(entity)
        return next(iterator, None)
    return entity


def invest_funds(
    projects: list[CharityProject],
    donations: list[Donation],
) -> set[InvestmentBase]:
    """Distribute open donations across open charity projects in FIFO order."""
    projects_iter, donations_iter = iter(projects), iter(donations)
    modified_entities: set[InvestmentBase] = set()

    project: InvestmentBase | None = next(projects_iter, None)
    donation: InvestmentBase | None = next(donations_iter, None)

    while project is not None and donation is not None:
        transfer = min(
            project.full_amount - project.invested_amount,
            donation.full_amount - donation.invested_amount,
        )
        project = _apply_transfer(
            project,
            projects_iter,
            transfer,
            modified_entities,
        )
        donation = _apply_transfer(
            donation,
            donations_iter,
            transfer,
            modified_entities,
        )

    return modified_entities
