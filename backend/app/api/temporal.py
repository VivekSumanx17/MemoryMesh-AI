from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import SessionLocal

from app.schemas.temporal import (
    TemporalQuery,
    TemporalResponse,
    TimelineResponse
)

from app.services.temporal_service import (
    get_knowledge_at,
    get_timeline,
    get_entities
)


router = APIRouter(
    prefix="/api/temporal",
    tags=["Temporal Reasoning"]
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.post(
    "/query",
    response_model=TemporalResponse
)
def query_knowledge(
    request: TemporalQuery,
    db: Session = Depends(get_db)
):
    return get_knowledge_at(db, request)


@router.get(
    "/timeline",
    response_model=TimelineResponse
)
def knowledge_timeline(
    entity: str,
    attribute: Optional[str] = None,
    context: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return get_timeline(
        db,
        entity,
        attribute,
        context
    )


@router.get("/entities")
def list_entities(
    db: Session = Depends(get_db)
):
    return {
        "entities": get_entities(db)
    }