from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.memory import Memory


class MemoryMatcher:

    @staticmethod
    def normalize(value):
        return " ".join(
            str(value or "").strip().lower().split()
        )

    @classmethod
    def find_related_memories(
        cls,
        db: Session,
        incoming_memory: Memory
    ):

        return (
            db.query(Memory)
            .filter(
                Memory.id != incoming_memory.id,
                func.lower(func.trim(Memory.entity))
                == cls.normalize(incoming_memory.entity),

                func.lower(func.trim(Memory.attribute))
                == cls.normalize(incoming_memory.attribute),

                func.lower(func.trim(Memory.context))
                == cls.normalize(incoming_memory.context),

                Memory.status.in_(
                    ["active", "historical"]
                )
            )
            .order_by(Memory.id.desc())
            .all()
        )

    @classmethod
    def find_active_memory(
        cls,
        db: Session,
        incoming_memory: Memory
    ):

        related = cls.find_related_memories(
            db,
            incoming_memory
        )

        for memory in related:
            if memory.status == "active":
                return memory

        return None

    @classmethod
    def is_duplicate(
        cls,
        incoming_memory: Memory,
        existing_memory: Memory
    ):

        return (
            cls.normalize(incoming_memory.value)
            == cls.normalize(existing_memory.value)
        )