from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime
from pydantic import ConfigDict

class ResolutionAction(str, Enum):
    ADD = "ADD"
    MERGE = "MERGE"
    UPDATE = "UPDATE"
    DISPUTE = "DISPUTE"
    QUARANTINE = "QUARANTINE"
    REJECT = "REJECT"


class ResolutionDecision(BaseModel):
    memory_id: int

    action: ResolutionAction

    related_memory_id: int | None = None

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0
    )

    reason: str


class ResolutionResponse(BaseModel):
    processed: int = 0

    decisions: list[ResolutionDecision] = Field(
        default_factory=list
    )


class ConflictResponse(BaseModel):
    memory_id: int
    entity: str
    attribute: str
    incoming_value: str
    existing_value: str | None = None
    context: str
    confidence: float
    reason: str | None = None
    
class DecisionLogResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: int
    memory_id: int
    related_memory_id: int | None = None

    action: ResolutionAction
    confidence: float
    reason: str

    previous_status: str
    new_status: str

    created_at: datetime


class ResolutionStatsResponse(BaseModel):

    total: int
    pending: int
    active: int
    historical: int
    disputed: int
    quarantined: int
    rejected: int

    decision_logs: int