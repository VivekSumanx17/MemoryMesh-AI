from types import SimpleNamespace
from datetime import datetime, timezone

from app.services.conflict_detector import (
    ConflictDetector,
    ConflictType
)


def memory(
    memory_id,
    value,
    day=2,
    raw_text=""
):

    return SimpleNamespace(
        id=memory_id,
        entity="Server A",
        attribute="python_version",
        value=value,
        context="production",
        observed_at=datetime(
            2026, 12, day,
            tzinfo=timezone.utc
        ),
        raw_text=raw_text
    )


existing = memory(1, "3.10")

tests = [

    (
        "New knowledge",
        memory(2, "3.12"),
        None,
        ConflictType.NEW
    ),

    (
        "Duplicate knowledge",
        memory(2, "3.10"),
        existing,
        ConflictType.DUPLICATE
    ),

    (
        "Knowledge update",
        memory(
            2,
            "3.12",
            3,
            "Server A upgraded to Python 3.12"
        ),
        existing,
        ConflictType.UPDATE_CANDIDATE
    ),

    (
        "Contradiction",
        memory(2, "3.9", 3),
        existing,
        ConflictType.CONTRADICTION
    ),

    (
        "Outdated information",
        memory(2, "3.8", 1),
        existing,
        ConflictType.OUTDATED
    ),

    (
        "Invalid information",
        memory(2, ""),
        existing,
        ConflictType.INVALID
    )
]


passed = 0

for name, incoming, existing_memory, expected in tests:

    result = ConflictDetector.detect(
        incoming,
        existing_memory
    )

    if result.conflict_type == expected:

        print(
            f"PASS: {name} -> "
            f"{result.conflict_type.value}"
        )

        passed += 1

    else:

        print(
            f"FAIL: {name} -> "
            f"{result.conflict_type.value}"
        )


print()
print(f"Tests passed: {passed}/{len(tests)}")

assert passed == len(tests), "Some tests failed."