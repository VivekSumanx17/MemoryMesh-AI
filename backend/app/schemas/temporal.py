from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, ConfigDict


class TemporalQuery(BaseModel):
    entity: str
    attribute: Optional[str] = None
    context: Optional[str] = None
    as_of: Optional[datetime] = None


class TemporalMemory(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    entity: str
    attribute: str
    value: str
    context: Optional[str] = None
    status: str
    confidence: Optional[float] = None
    source_id: int
    observed_at: Optional[datetime] = None
    valid_from: Optional[datetime] = None
    valid_to: Optional[datetime] = None
    created_at: Optional[datetime] = None


class TemporalResponse(BaseModel):
    entity: str
    as_of: datetime
    count: int
    memories: List[TemporalMemory]


class TimelineResponse(BaseModel):
    entity: str
    count: int
    memories: List[TemporalMemory]