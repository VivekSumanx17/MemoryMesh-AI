from datetime import timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.source import Source
from app.models.memory import Memory
from app.models.evidence import Evidence
from app.schemas.memory import (
    MemoryCreate,
    MemoryResponse
)

router = APIRouter(
    prefix="/api/memories",
    tags=["Memories"]
)


@router.post("", response_model=MemoryResponse, status_code=201)
def create_memory(
    data: MemoryCreate,
    db: Session = Depends(get_db)
):
    source = db.get(Source, data.source_id)

    if not source:
        raise HTTPException(
            status_code=404,
            detail="Source not found"
        )

    values = data.model_dump()

    observed = values["observed_at"]

    if observed is not None:
        if observed.tzinfo is None:
            raise HTTPException(
                status_code=422,
                detail="observed_at must include timezone"
            )

        values["observed_at"] = observed.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

    memory = Memory(
        **values,
        status="pending",
        confidence=0.0
    )

    db.add(memory)
    db.flush()

    if data.raw_text:
        evidence = Evidence(
            memory_id=memory.id,
            source_id=data.source_id,
            content=data.raw_text
        )

        db.add(evidence)

    db.commit()
    db.refresh(memory)

    return memory


@router.get("", response_model=list[MemoryResponse])
def get_memories(db: Session = Depends(get_db)):
    return db.query(Memory).order_by(
        Memory.id.desc()
    ).all()


@router.get("/{memory_id}", response_model=MemoryResponse)
def get_memory(
    memory_id: int,
    db: Session = Depends(get_db)
):
    memory = db.get(Memory, memory_id)

    if not memory:
        raise HTTPException(
            status_code=404,
            detail="Memory not found"
        )

    return memory