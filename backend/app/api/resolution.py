from fastapi import (
    APIRouter,
    Depends,
    Query
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.models.memory import Memory
from app.models.decision_log import DecisionLog

from app.services.resolution_service import ResolutionService
from app.services.audit_service import AuditService

from app.schemas.resolution import (
    ResolutionResponse,
    DecisionLogResponse,
    ResolutionStatsResponse
)


router = APIRouter(
    prefix="/api/resolution",
    tags=["Resolution"]
)


# 1. Process pending memories

@router.post(
    "/process",
    response_model=ResolutionResponse
)
def process_pending_memories(
    limit: int = Query(
        default=100,
        ge=1,
        le=1000
    ),
    db: Session = Depends(get_db)
):

    return ResolutionService.process_pending(
        db=db,
        limit=limit,
        commit=True
    )


# 2. Preview resolution decisions

@router.post(
    "/preview",
    response_model=ResolutionResponse
)
def preview_resolution(
    limit: int = Query(
        default=100,
        ge=1,
        le=1000
    ),
    db: Session = Depends(get_db)
):

    return ResolutionService.process_pending(
        db=db,
        limit=limit,
        commit=False
    )


# Helper for displaying memory details

def serialize_memory(memory):

    return {
        "id": memory.id,
        "entity": memory.entity,
        "attribute": memory.attribute,
        "value": memory.value,
        "context": memory.context,
        "status": memory.status,
        "confidence": memory.confidence,
        "source_id": memory.source_id,
        "observed_at": memory.observed_at,
        "valid_from": memory.valid_from,
        "valid_to": memory.valid_to
    }


# 3. Retrieve disputed memories

@router.get("/conflicts")
def get_conflicts(
    limit: int = Query(
        default=100,
        ge=1,
        le=1000
    ),
    db: Session = Depends(get_db)
):

    memories = (
        db.query(Memory)
        .filter(Memory.status == "disputed")
        .order_by(Memory.id.desc())
        .limit(limit)
        .all()
    )

    results = []

    for memory in memories:

        item = serialize_memory(memory)

        latest_log = (
            db.query(DecisionLog)
            .filter(
                DecisionLog.memory_id == memory.id
            )
            .order_by(DecisionLog.id.desc())
            .first()
        )

        item["reason"] = (
            latest_log.reason
            if latest_log else None
        )

        item["related_memory_id"] = (
            latest_log.related_memory_id
            if latest_log else None
        )

        results.append(item)

    return results


# 4. Retrieve quarantined memories

@router.get("/quarantined")
def get_quarantined_memories(
    limit: int = Query(
        default=100,
        ge=1,
        le=1000
    ),
    db: Session = Depends(get_db)
):

    memories = (
        db.query(Memory)
        .filter(Memory.status == "quarantined")
        .order_by(Memory.id.desc())
        .limit(limit)
        .all()
    )

    return [
        serialize_memory(memory)
        for memory in memories
    ]


# 5. Retrieve decision audit logs

@router.get(
    "/logs",
    response_model=list[DecisionLogResponse]
)
def get_decision_logs(
    limit: int = Query(
        default=100,
        ge=1,
        le=1000
    ),
    db: Session = Depends(get_db)
):

    return AuditService.get_logs(
        db=db,
        limit=limit
    )


# 6. Retrieve resolution statistics

@router.get(
    "/stats",
    response_model=ResolutionStatsResponse
)
def get_resolution_stats(
    db: Session = Depends(get_db)
):

    def count_status(status):

        return (
            db.query(Memory)
            .filter(Memory.status == status)
            .count()
        )

    return ResolutionStatsResponse(
        total=db.query(Memory).count(),

        pending=count_status("pending"),
        active=count_status("active"),
        historical=count_status("historical"),
        disputed=count_status("disputed"),
        quarantined=count_status("quarantined"),
        rejected=count_status("rejected"),

        decision_logs=(
            db.query(DecisionLog).count()
        )
    )