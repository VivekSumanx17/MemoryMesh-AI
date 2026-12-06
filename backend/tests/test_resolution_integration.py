from datetime import datetime, timezone, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base

from app.models.memory import Memory
from app.models.source import Source
from app.models.evidence import Evidence
from app.models.memory_link import MemoryLink
from app.models.decision_log import DecisionLog

from app.services.resolution_service import ResolutionService
from app.schemas.resolution import ResolutionAction


# Separate temporary database.
# Does not modify the actual project database.

engine = create_engine("sqlite:///:memory:")

TestingSession = sessionmaker(
    bind=engine,
    autoflush=True
)

Base.metadata.create_all(bind=engine)

db = TestingSession()

now = datetime.now(timezone.utc).replace(
    tzinfo=None
)


def create_source(name, reliability):

    source = Source(
        name=name,
        source_type="system",
        reliability=reliability
    )

    db.add(source)
    db.flush()

    return source


def create_memory(
    value,
    source,
    observed_at,
    raw_text,
    evidence_text=None
):

    memory = Memory(
        entity="Integration Test Server",
        attribute="python_version",
        value=value,
        context="production",
        source_id=source.id,
        raw_text=raw_text,
        observed_at=observed_at,
        status="pending"
    )

    db.add(memory)
    db.flush()

    evidence = Evidence(
        memory_id=memory.id,
        source_id=source.id,
        content=(
            evidence_text
            if evidence_text is not None
            else raw_text
        )
    )

    db.add(evidence)
    db.commit()

    return memory


def process_and_verify(
    name,
    memory,
    expected_action,
    expected_status
):

    response = ResolutionService.process_pending(
        db,
        commit=True
    )

    assert response.processed == 1

    decision = response.decisions[0]

    db.refresh(memory)

    assert decision.memory_id == memory.id

    assert decision.action == expected_action, (
        f"Expected {expected_action}, "
        f"got {decision.action}"
    )

    assert memory.status == expected_status, (
        f"Expected status {expected_status}, "
        f"got {memory.status}"
    )

    log = (
        db.query(DecisionLog)
        .filter(
            DecisionLog.memory_id == memory.id
        )
        .first()
    )

    assert log is not None
    assert log.action == expected_action.value
    assert log.new_status == expected_status
    assert log.previous_status == "pending"

    print(
        f"PASS: {name} -> "
        f"{decision.action.value} | "
        f"Confidence: {decision.confidence}"
    )

    return decision


try:

    trusted = create_source(
        "Trusted Deployment Logs",
        1.0
    )

    untrusted = create_source(
        "Unverified Message",
        0.1
    )

    medium = create_source(
        "Unconfirmed Report",
        0.6
    )

    db.commit()

    # TEST 1: ADD

    first = create_memory(
        "3.10",
        trusted,
        now - timedelta(days=3),
        "Server uses Python 3.10."
    )

    # Verify preview does not save changes.

    preview = ResolutionService.process_pending(
        db,
        commit=False
    )

    assert preview.processed == 1
    assert preview.decisions[0].action == ResolutionAction.ADD

    db.refresh(first)

    assert first.status == "pending"
    assert db.query(DecisionLog).count() == 0

    print("PASS: Preview rollback")

    process_and_verify(
        "New knowledge",
        first,
        ResolutionAction.ADD,
        "active"
    )


    # TEST 2: MERGE

    duplicate = create_memory(
        "3.10",
        trusted,
        now - timedelta(days=2),
        "Server uses Python 3.10."
    )

    process_and_verify(
        "Duplicate knowledge",
        duplicate,
        ResolutionAction.MERGE,
        "rejected"
    )

    db.refresh(first)

    assert first.status == "active"


    # TEST 3: UPDATE

    updated = create_memory(
        "3.12",
        trusted,
        now - timedelta(days=1),
        "Server upgraded from Python 3.10 to 3.12."
    )

    process_and_verify(
        "Knowledge update",
        updated,
        ResolutionAction.UPDATE,
        "active"
    )

    db.refresh(first)

    assert first.status == "historical"

    assert first.valid_to == updated.valid_from

    assert updated.valid_to is None

    print("PASS: Historical knowledge preserved")


    # TEST 4: DISPUTE

    conflict = create_memory(
        "3.9",
        medium,
        now,
        "Server uses Python 3.9."
    )

    process_and_verify(
        "Contradictory knowledge",
        conflict,
        ResolutionAction.DISPUTE,
        "disputed"
    )


    # TEST 5: QUARANTINE

    suspicious = create_memory(
        "5.99",
        untrusted,
        now,
        "Unverified information.",
        evidence_text="No supporting evidence."
    )

    process_and_verify(
        "Suspicious knowledge",
        suspicious,
        ResolutionAction.QUARANTINE,
        "quarantined"
    )


    # TEST 6: REJECT

    invalid = create_memory(
        "",
        trusted,
        now,
        "Invalid memory value."
    )

    process_and_verify(
        "Invalid knowledge",
        invalid,
        ResolutionAction.REJECT,
        "rejected"
    )


    # TEST 7: OUTDATED

    outdated = create_memory(
        "3.8",
        trusted,
        now - timedelta(days=10),
        "Server uses Python 3.8."
    )

    process_and_verify(
        "Outdated knowledge",
        outdated,
        ResolutionAction.DISPUTE,
        "disputed"
    )


    # TEST 8: WEAK UPDATE

    weak_update = create_memory(
        "3.13",
        medium,
        now,
        "Server upgraded to Python 3.13."
    )

    process_and_verify(
        "Weak update",
        weak_update,
        ResolutionAction.DISPUTE,
        "disputed"
    )


    # FINAL DATABASE VERIFICATION

    active = (
        db.query(Memory)
        .filter(Memory.status == "active")
        .all()
    )

    assert len(active) == 1
    assert active[0].value == "3.12"

    assert db.query(Memory).count() == 8

    assert db.query(Evidence).count() == 8

    assert db.query(DecisionLog).count() == 8

    assert db.query(MemoryLink).count() == 5

    assert (
        db.query(Memory)
        .filter(Memory.status == "pending")
        .count()
    ) == 0

    print("PASS: Active knowledge protected")
    print("PASS: Evidence preserved")
    print("PASS: Memory relationships created")
    print("PASS: Decision audit logs preserved")


    # Verify repeated processing is safe.

    result = ResolutionService.process_pending(
        db,
        commit=True
    )

    assert result.processed == 0
    assert db.query(DecisionLog).count() == 8

    print("PASS: No duplicate processing")

    print()
    print("=" * 50)
    print("ALL INTEGRATION TESTS PASSED")
    print("=" * 50)

    print("Memories:", db.query(Memory).count())
    print("Evidence:", db.query(Evidence).count())
    print("Decision logs:", db.query(DecisionLog).count())
    print("Memory links:", db.query(MemoryLink).count())

finally:

    db.close()
    engine.dispose()