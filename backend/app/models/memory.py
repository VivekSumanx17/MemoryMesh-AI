from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text,
    Float, DateTime, ForeignKey
)
from app.core.database import Base


class Memory(Base):
    __tablename__ = "memories"

    id = Column(Integer, primary_key=True, index=True)

    entity = Column(String(255), nullable=False, index=True)

    attribute = Column(String(255), nullable=False, index=True)

    value = Column(Text, nullable=False)

    context = Column(String(255), default="general")

    source_id = Column(
        Integer,
        ForeignKey("sources.id"),
        nullable=False
    )

    raw_text = Column(Text, nullable=True)

    status = Column(
        String(50),
        default="pending",
        index=True
    )

    confidence = Column(Float, default=0.0)

    observed_at = Column(DateTime, nullable=True)

    valid_from = Column(DateTime, nullable=True)

    valid_to = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )