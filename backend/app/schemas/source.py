from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class SourceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)

    source_type: str = Field(
        min_length=1,
        max_length=100
    )

    reliability: float = Field(
        default=0.5,
        ge=0,
        le=1
    )


class SourceResponse(SourceCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)