from datetime import datetime, timezone

from sqlalchemy import or_, func
from sqlalchemy.orm import Session

from app.models.memory import Memory
from app.schemas.temporal import TemporalQuery


ACCEPTED_STATUSES = ("active", "historical")


def normalize_datetime(value: datetime) -> datetime:
    if value.tzinfo is not None:
        return value.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

    return value


def base_query(
    db: Session,
    entity: str,
    attribute: str = None,
    context: str = None
):
    query = db.query(Memory).filter(
        func.lower(Memory.entity)
        == entity.strip().lower()
    )

    if attribute:
        query = query.filter(
            func.lower(Memory.attribute)
            == attribute.strip().lower()
        )

    if context:
        query = query.filter(
            func.lower(Memory.context)
            == context.strip().lower()
        )

    return query


def get_knowledge_at(
    db: Session,
    request: TemporalQuery
):
    as_of = normalize_datetime(
        request.as_of or datetime.now(timezone.utc)
    )

    query = base_query(
        db,
        request.entity,
        request.attribute,
        request.context
    )

    memories = query.filter(
        Memory.status.in_(ACCEPTED_STATUSES),
        Memory.valid_from.isnot(None),
        Memory.valid_from <= as_of,
        or_(
            Memory.valid_to.is_(None),
            Memory.valid_to > as_of
        )
    ).order_by(
        Memory.valid_from.desc(),
        Memory.id.desc()
    ).all()

    return {
        "entity": request.entity,
        "as_of": as_of.replace(tzinfo=timezone.utc),
        "count": len(memories),
        "memories": memories
    }


def get_timeline(
    db: Session,
    entity: str,
    attribute: str = None,
    context: str = None
):
    query = base_query(
        db,
        entity,
        attribute,
        context
    )

    memories = query.order_by(
        func.coalesce(
            Memory.valid_from,
            Memory.observed_at,
            Memory.created_at
        ).asc(),
        Memory.id.asc()
    ).all()

    return {
        "entity": entity,
        "count": len(memories),
        "memories": memories
    }


def get_entities(db: Session):
    rows = db.query(
        Memory.entity
    ).distinct().order_by(
        Memory.entity
    ).all()

    return [row[0] for row in rows]