from datetime import datetime
from typing import Optional, List, Literal

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    entity: Optional[str] = None
    attribute: Optional[str] = None
    context: Optional[str] = None
    mode: Literal["keyword", "semantic", "hybrid"] = "hybrid"
    include_history: bool = False
    include_related: bool = False
    as_of: Optional[datetime] = None
    min_confidence: float = Field(default=0.0, ge=0, le=1)
    limit: int = Field(default=10, ge=1, le=100)


class SearchResult(BaseModel):
    memory_id: int
    entity: str
    attribute: str
    value: str
    context: Optional[str] = None
    status: str
    source_id: int
    confidence: float
    keyword_score: float
    semantic_score: Optional[float] = None
    relevance_score: float
    match_type: str
    valid_from: Optional[datetime] = None
    valid_to: Optional[datetime] = None


class SearchResponse(BaseModel):
    query: str
    mode: str
    effective_mode: str
    count: int
    results: List[SearchResult]
    warning: Optional[str] = None
