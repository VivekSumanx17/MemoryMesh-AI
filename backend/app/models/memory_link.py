from sqlalchemy import (
    Column, Integer, String, ForeignKey
)
from app.core.database import Base


class MemoryLink(Base):
    __tablename__ = "memory_links"

    id = Column(Integer, primary_key=True, index=True)

    from_memory_id = Column(
        Integer,
        ForeignKey("memories.id"),
        nullable=False
    )

    to_memory_id = Column(
        Integer,
        ForeignKey("memories.id"),
        nullable=False
    )

    relationship = Column(
        String(100),
        nullable=False
    )