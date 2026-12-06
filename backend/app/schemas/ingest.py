import re

from datetime import datetime, timezone
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    field_validator,
    model_validator
)


class IngestRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    text: str = Field(
        min_length=1,
        max_length=20000
    )

    source_id: int = Field(gt=0)

    observed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    mode: Literal["gemini", "fallback"] = "gemini"

    @field_validator("observed_at")
    @classmethod
    def validate_observed_at(cls, value):

        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "observed_at must include a timezone"
            )

        return value.astimezone(timezone.utc)


class ExtractedMemory(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    entity: str = Field(
        min_length=1,
        max_length=255
    )

    attribute: str = Field(
        min_length=1,
        max_length=100
    )

    value: str = Field(
        min_length=1,
        max_length=2000
    )

    context: str = Field(
        default="general",
        min_length=1,
        max_length=100
    )

    is_update: bool = False

    previous_value: str | None = None

    evidence: str = Field(
        min_length=1,
        max_length=20000
    )

    @field_validator("attribute")
    @classmethod
    def normalize_attribute(cls, value):

        value = value.lower().strip()

        value = re.sub(
            r"[^a-z0-9]+",
            "_",
            value
        ).strip("_")

        if not value:
            raise ValueError(
                "Invalid attribute name"
            )

        return value

    @field_validator("context")
    @classmethod
    def normalize_context(cls, value):

        return value.lower().strip()

    @model_validator(mode="after")
    def validate_update(self):

        if (
            self.previous_value is not None
            and not self.is_update
        ):
            raise ValueError(
                "previous_value requires is_update=True"
            )

        return self


class ExtractionResult(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    memories: list[ExtractedMemory] = Field(
        max_length=100
    )


class IngestPreviewResponse(BaseModel):

    success: bool

    mode: Literal["gemini", "fallback"]

    model: str | None = None

    source_id: int

    observed_at: datetime

    extracted_count: int = Field(ge=0)

    rejected_count: int = Field(
        default=0,
        ge=0
    )

    duplicate_count: int = Field(
        default=0,
        ge=0
    )

    memories: list[ExtractedMemory]


class IngestResponse(BaseModel):

    success: bool

    mode: Literal["gemini", "fallback"]

    model: str | None = None

    extracted_count: int = Field(ge=0)

    stored_count: int = Field(ge=0)

    memory_ids: list[int] = Field(
        default_factory=list
    )

    message: str