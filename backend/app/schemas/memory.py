from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class MemoryStatus(str, Enum):
    pending = "pending"
    active = "active"
    historical = "historical"
    disputed = "disputed"
    rejected = "rejected"
    quarantined = "quarantined"


class MemoryCreate(BaseModel):
    entity: str = Field(min_length=1, max_length=255)

    attribute: str = Field(min_length=1, max_length=255)

    value: str = Field(min_length=1)

    context: str = "general"

    source_id: int = Field(gt=0)

    raw_text: Optional[str] = None

    observed_at: Optional[datetime] = None


class MemoryResponse(MemoryCreate):
    id: int
    status: MemoryStatus
    confidence: float

    valid_from: Optional[datetime] = None
    valid_to: Optional[datetime] = None

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)