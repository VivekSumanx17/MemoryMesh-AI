from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    DateTime,
    ForeignKey
)

from app.core.database import Base
from app.models.memory import Memory


class DecisionLog(Base):

    __tablename__ = "decision_logs"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    memory_id = Column(
        Integer,
        ForeignKey(Memory.id),
        nullable=False,
        index=True
    )

    related_memory_id = Column(
        Integer,
        ForeignKey(Memory.id),
        nullable=True
    )

    action = Column(
        String(30),
        nullable=False,
        index=True
    )

    confidence = Column(
        Float,
        nullable=False
    )

    reason = Column(
        Text,
        nullable=False
    )

    previous_status = Column(
        String(30),
        nullable=False
    )

    new_status = Column(
        String(30),
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(
            timezone.utc
        ).replace(tzinfo=None),
        nullable=False
    )