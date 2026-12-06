import re

from datetime import timezone
from enum import Enum
from dataclasses import dataclass

from app.services.memory_matcher import MemoryMatcher


class ConflictType(str, Enum):

    NEW = "NEW"
    DUPLICATE = "DUPLICATE"
    UPDATE_CANDIDATE = "UPDATE_CANDIDATE"
    CONTRADICTION = "CONTRADICTION"
    OUTDATED = "OUTDATED"
    INVALID = "INVALID"


@dataclass
class ConflictResult:

    conflict_type: ConflictType
    reason: str
    existing_memory_id: int | None = None


class ConflictDetector:

    UPDATE_PATTERNS = [
        r"\bupgraded\b",
        r"\bmigrated\b",
        r"\bupdated\b",
        r"\bchanged\b",
        r"\breplaced\b",
        r"\bswitched\b",
        r"\bdowngraded\b",
        r"\bnow uses\b",
        r"\bno longer\b",
        r"\btransitioned\b"
    ]

    @staticmethod
    def is_valid(memory):

        fields = [
            memory.entity,
            memory.attribute,
            memory.value
        ]

        return all(
            field is not None
            and str(field).strip()
            for field in fields
        )

    @classmethod
    def has_update_signal(cls, raw_text):

        text = str(raw_text or "").lower()

        return any(
            re.search(pattern, text)
            for pattern in cls.UPDATE_PATTERNS
        )

    @staticmethod
    def normalize_datetime(value):

        if value is None:
            return None

        if value.tzinfo is None:
            return value.replace(
                tzinfo=timezone.utc
            )

        return value.astimezone(timezone.utc)

    @classmethod
    def is_older(cls, incoming, existing):

        incoming_date = cls.normalize_datetime(
            getattr(incoming, "observed_at", None)
        )

        existing_date = cls.normalize_datetime(
            getattr(existing, "observed_at", None)
        )

        if incoming_date is None or existing_date is None:
            return False

        return incoming_date < existing_date

    @classmethod
    def detect(
        cls,
        incoming,
        existing=None,
        raw_text=None
    ):

        if not cls.is_valid(incoming):

            return ConflictResult(
                conflict_type=ConflictType.INVALID,
                reason="Required memory fields are missing."
            )

        if existing is None:

            return ConflictResult(
                conflict_type=ConflictType.NEW,
                reason="No existing active memory found."
            )

        if MemoryMatcher.is_duplicate(
            incoming,
            existing
        ):

            return ConflictResult(
                conflict_type=ConflictType.DUPLICATE,
                reason="Incoming value matches existing value.",
                existing_memory_id=existing.id
            )

        if cls.is_older(incoming, existing):

            return ConflictResult(
                conflict_type=ConflictType.OUTDATED,
                reason="Incoming information is older.",
                existing_memory_id=existing.id
            )

        text = raw_text or getattr(
            incoming,
            "raw_text",
            ""
        )

        if cls.has_update_signal(text):

            return ConflictResult(
                conflict_type=ConflictType.UPDATE_CANDIDATE,
                reason="Possible knowledge update detected.",
                existing_memory_id=existing.id
            )

        return ConflictResult(
            conflict_type=ConflictType.CONTRADICTION,
            reason="Different values without a clear update signal.",
            existing_memory_id=existing.id
        )