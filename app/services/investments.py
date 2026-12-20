"""Investment distribution service for projects and donations."""

from collections.abc import Iterable

from app.models.base import InvestmentBase, utc_now


def close_invested_entity(entity: InvestmentBase) -> None:
    """Mark an investment entity as fully invested and set its close date."""
    entity.invested_amount = entity.full_amount
    entity.fully_invested = True
    entity.close_date = utc_now()


def invest_funds(
    target: InvestmentBase,
    sources: Iterable[InvestmentBase],
) -> list[InvestmentBase]:
    """Distribute funds between a new target and open sources in FIFO order."""
    modified_entities: list[InvestmentBase] = []

    for source in sources:
        if target.fully_invested:
            break

        transfer = min(
            target.full_amount - target.invested_amount,
            source.full_amount - source.invested_amount,
        )

        for entity in (target, source):
            entity.invested_amount += transfer
            if entity.invested_amount == entity.full_amount:
                close_invested_entity(entity)

        modified_entities.append(source)

    return modified_entities
