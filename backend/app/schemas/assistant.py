from datetime import datetime
from typing import Optional, Literal

from pydantic import BaseModel, Field


class AssistantRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)

    mode: Literal[
        "keyword", "semantic", "hybrid"
    ] = "hybrid"

    entity: Optional[str] = None
    attribute: Optional[str] = None
    context: Optional[str] = None

    as_of: Optional[datetime] = None
    include_history: bool = False
    include_related: bool = False

    min_confidence: float = Field(
        default=0.5, ge=0, le=1
    )

    limit: int = Field(default=5, ge=1, le=20)

    use_llm: bool = True


class AssistantCitation(BaseModel):
    memory_id: int
    source_id: int
    entity: str
    attribute: str
    value: str
    context: Optional[str] = None
    status: str
    confidence: float
    relevance_score: float
    valid_from: Optional[datetime] = None
    valid_to: Optional[datetime] = None


class AssistantResponse(BaseModel):
    question: str
    answer: str

    status: Literal[
        "answered", "insufficient_knowledge"
    ]

    confidence: float

    generated_by: str
    model: Optional[str] = None

    effective_search_mode: str
    memories_used: int

    citations: list[AssistantCitation] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )