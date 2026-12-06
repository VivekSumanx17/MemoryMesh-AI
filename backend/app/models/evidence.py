from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, Text,
    ForeignKey, DateTime
)
from app.core.database import Base


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, index=True)

    memory_id = Column(
        Integer,
        ForeignKey("memories.id"),
        nullable=False
    )

    source_id = Column(
        Integer,
        ForeignKey("sources.id"),
        nullable=False
    )

    content = Column(Text, nullable=False)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )