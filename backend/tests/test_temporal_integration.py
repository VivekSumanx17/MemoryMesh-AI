from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.memory import Memory
from app.models.source import Source
from app.schemas.temporal import TemporalQuery

from app.services.temporal_service import (
    get_knowledge_at,
    get_timeline,
    get_entities
)


engine = create_engine("sqlite:///:memory:")

Source.__table__.create(engine)
Memory.__table__.create(engine)

Session = sessionmaker(bind=engine)
db = Session()


def date(value):
    return datetime.fromisoformat(value)


def add_memory(
    value,
    status,
    valid_from=None,
    valid_to=None,
    context="production"
):
    memory = Memory(
        entity="Test Server",
        attribute="python_version",
        value=value,
        context=context,
        source_id=1,
        status=status,
        confidence=0.85,
        valid_from=valid_from,
        valid_to=valid_to
    )

    db.add(memory)


def query(as_of=None, context="production"):
    result = get_knowledge_at(
        db,
        TemporalQuery(
            entity="Test Server",
            attribute="python_version",
            context=context,
            as_of=as_of
        )
    )

    return [
        memory.value
        for memory in result["memories"]
    ]


def run_tests():

    add_memory(
        "3.10",
        "historical",
        date("2026-12-01T00:00:00"),
        date("2026-12-02T00:00:00")
    )

    add_memory(
        "3.12",
        "active",
        date("2026-12-02T00:00:00")
    )

    add_memory("3.9", "disputed")
    add_memory("2.7", "quarantined")
    add_memory("4.0", "rejected")
    add_memory("3.8", "pending")

    add_memory(
        "3.11",
        "active",
        date("2026-12-01T00:00:00"),
        context="testing"
    )

    db.commit()

    assert query() == ["3.12"]
    print("PASS: Current knowledge")

    assert query(
        date("2026-12-01T12:00:00")
    ) == ["3.10"]
    print("PASS: Historical knowledge")

    assert query(
        date("2026-12-02T00:00:00")
    ) == ["3.12"]
    print("PASS: Exact transition boundary")

    assert query(
        date("2026-11-30T00:00:00")
    ) == []
    print("PASS: No knowledge before validity")

    assert query() == ["3.12"]
    print("PASS: Unaccepted knowledge excluded")

    assert query(
        context="testing"
    ) == ["3.11"]
    print("PASS: Context isolation")

    assert query(
        date("2026-12-02T05:30:00+05:30")
    ) == ["3.12"]
    print("PASS: Timezone normalization")

    timeline = get_timeline(
        db,
        "Test Server",
        "python_version",
        "production"
    )

    assert timeline["count"] == 6
    print("PASS: Complete knowledge timeline")

    assert "Test Server" in get_entities(db)
    print("PASS: Entity discovery")

    result = get_knowledge_at(
        db,
        TemporalQuery(entity="Unknown Entity")
    )

    assert result["count"] == 0
    print("PASS: Unknown entity handling")

    print("\n" + "=" * 50)
    print("ALL TEMPORAL TESTS PASSED")
    print("=" * 50)


if __name__ == "__main__":
    try:
        run_tests()
    finally:
        db.close()
        engine.dispose()