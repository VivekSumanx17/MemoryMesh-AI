from types import SimpleNamespace
from datetime import datetime, timezone, timedelta

from app.services.decision_engine import DecisionEngine
from app.schemas.resolution import ResolutionAction


now = datetime.now(timezone.utc)


def memory(
    memory_id,
    value,
    days_ago=0,
    raw_text="",
    confidence=0.7
):

    return SimpleNamespace(
        id=memory_id,
        entity="Server A",
        attribute="python_version",
        value=value,
        context="production",
        observed_at=now - timedelta(days=days_ago),
        raw_text=raw_text,
        confidence=confidence
    )


existing = memory(
    1,
    "3.10",
    days_ago=2
)


tests = [

    (
        "Accept new knowledge",
        memory(2, "3.12"),
        None,
        0.9,
        [0.9],
        2,
        ResolutionAction.ADD
    ),

    (
        "Merge duplicate knowledge",
        memory(3, "3.10"),
        existing,
        0.9,
        [0.9],
        2,
        ResolutionAction.MERGE
    ),

    (
        "Accept genuine update",
        memory(
            4,
            "3.12",
            raw_text="Server A upgraded to Python 3.12"
        ),
        existing,
        0.9,
        [0.95],
        3,
        ResolutionAction.UPDATE
    ),

    (
        "Dispute contradiction",
        memory(5, "3.9"),
        existing,
        0.6,
        [0.6],
        1,
        ResolutionAction.DISPUTE
    ),

    (
        "Quarantine suspicious knowledge",
        memory(6, "5.99"),
        existing,
        0.1,
        [0.1],
        0,
        ResolutionAction.QUARANTINE
    ),

    (
        "Reject invalid knowledge",
        memory(7, ""),
        existing,
        0.9,
        [0.9],
        3,
        ResolutionAction.REJECT
    ),

    (
        "Prevent outdated overwrite",
        memory(
            8,
            "3.8",
            days_ago=5
        ),
        existing,
        0.9,
        [0.9],
        3,
        ResolutionAction.DISPUTE
    ),

    (
        "Dispute weak update",
        memory(
            9,
            "3.13",
            raw_text="Server A upgraded to Python 3.13"
        ),
        existing,
        0.5,
        [0.5],
        1,
        ResolutionAction.DISPUTE
    )
]


passed = 0


for (
    name,
    incoming,
    current,
    reliability,
    evidence,
    sources,
    expected
) in tests:

    decision = DecisionEngine.decide(
        incoming=incoming,
        existing=current,
        source_reliability=reliability,
        evidence_scores=evidence,
        independent_source_count=sources
    )

    if decision.action == expected:

        print(
            f"PASS: {name} -> "
            f"{decision.action.value} | "
            f"Confidence: {decision.confidence}"
        )

        passed += 1

    else:

        print(
            f"FAIL: {name} | "
            f"Expected: {expected.value} | "
            f"Actual: {decision.action.value}"
        )

    print(f"Reason: {decision.reason}")
    print()


print(f"Tests passed: {passed}/{len(tests)}")

assert passed == len(tests), "Some tests failed."