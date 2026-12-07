import json

from datetime import datetime
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.memory import Memory
from app.models.source import Source
from app.models.memory_link import MemoryLink

from app.schemas.assistant import AssistantRequest
from app.services.assistant_service import ask_assistant


def run_tests():

    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    db = Session()

    passed = 0

    def check(name, condition):
        nonlocal passed

        assert condition, f"FAIL: {name}"

        passed += 1
        print(f"PASS: {name}")

    try:

        source = Source(
            name="Assistant Test Source",
            source_type="system",
            reliability=0.9
        )

        db.add(source)
        db.flush()

        def add_memory(
            value,
            status,
            confidence,
            start=None,
            end=None
        ):

            memory = Memory(
                entity="Server Alpha",
                attribute="python_version",
                value=value,
                context="production",
                source_id=source.id,
                status=status,
                confidence=confidence,
                valid_from=start,
                valid_to=end
            )

            db.add(memory)
            db.flush()

            return memory.id

        active_id = add_memory(
            "3.12",
            "active",
            0.9,
            datetime(2026, 12, 2)
        )

        historical_id = add_memory(
            "3.10",
            "historical",
            0.85,
            datetime(2026, 11, 1),
            datetime(2026, 12, 2)
        )

        disputed_id = add_memory(
            "3.9", "disputed", 0.95
        )

        quarantined_id = add_memory(
            "2.7", "quarantined", 0.99
        )

        pending_id = add_memory(
            "3.14", "pending", 0.99
        )

        db.commit()

        def ask(**kwargs):

            data = {
                "question": "Server Alpha python version",
                "mode": "keyword",
                "use_llm": False
            }

            data.update(kwargs)

            return ask_assistant(
                db,
                AssistantRequest(**data)
            )

        # Test 1: Active knowledge

        response = ask()

        check(
            "Active knowledge retrieval",
            response.status == "answered"
            and "3.12" in response.answer
        )

        # Test 2: Historical exclusion

        check(
            "Historical knowledge excluded by default",
            all(
                c.memory_id != historical_id
                for c in response.citations
            )
        )

        # Test 3: Disputed exclusion

        check(
            "Disputed memory excluded",
            all(
                c.memory_id != disputed_id
                for c in response.citations
            )
        )

        # Test 4: Quarantine exclusion

        check(
            "Quarantined memory excluded",
            all(
                c.memory_id != quarantined_id
                for c in response.citations
            )
        )

        # Test 5: Pending exclusion

        check(
            "Pending memory excluded",
            all(
                c.memory_id != pending_id
                for c in response.citations
            )
        )

        # Test 6: Historical retrieval

        response = ask(include_history=True)

        check(
            "Historical knowledge supported",
            any(
                c.memory_id == historical_id
                for c in response.citations
            )
        )

        # Test 7: Temporal question

        response = ask(
            as_of=datetime(2026, 11, 20)
        )

        check(
            "Temporal answer uses correct old value",
            "3.10" in response.answer
            and all(
                c.memory_id == historical_id
                for c in response.citations
            )
        )

        # Test 8: Unknown knowledge

        response = ask(
            question="zzunknownxyz"
        )

        check(
            "Unknown knowledge safely handled",
            response.status == "insufficient_knowledge"
            and response.memories_used == 0
        )

        # Test 9: Confidence threshold

        response = ask(min_confidence=0.95)

        check(
            "Minimum confidence enforced",
            response.status == "insufficient_knowledge"
        )

        # Test 10: Citation validation

        response = ask()

        check(
            "Valid source and memory citations",
            len(response.citations) == 1
            and response.citations[0].source_id == source.id
            and response.citations[0].memory_id == active_id
        )

        # Test 11: Confidence calculation

        check(
            "Confidence calculation",
            response.confidence == 0.9
        )

        # Test 12: Gemini success

        with patch(
            "app.services.assistant_service.GeminiService"
        ) as mock:

            mock.return_value.generate.return_value = {
                "success": True,
                "model": "mock-gemini",
                "text": json.dumps({
                    "answer": "Server Alpha uses Python 3.12.",
                    "memory_ids": [active_id]
                })
            }

            response = ask(use_llm=True)

            check(
                "Gemini answer generation",
                response.generated_by == "gemini"
                and "3.12" in response.answer
            )

        # Test 13: Gemini failure

        with patch(
            "app.services.assistant_service.GeminiService"
        ) as mock:

            mock.side_effect = RuntimeError(
                "API unavailable"
            )

            response = ask(use_llm=True)

            check(
                "Gemini failure fallback",
                response.generated_by == "local"
                and "3.12" in response.answer
                and len(response.warnings) > 0
            )

        # Test 14: Fabricated citation

        with patch(
            "app.services.assistant_service.GeminiService"
        ) as mock:

            mock.return_value.generate.return_value = {
                "success": True,
                "model": "mock-gemini",
                "text": json.dumps({
                    "answer": "Invalid knowledge",
                    "memory_ids": [999999]
                })
            }

            response = ask(use_llm=True)

            check(
                "Fabricated citation rejected",
                response.generated_by == "local"
                and "Invalid knowledge" not in response.answer
            )

        # Test 15: Invalid Gemini JSON

        with patch(
            "app.services.assistant_service.GeminiService"
        ) as mock:

            mock.return_value.generate.return_value = {
                "success": True,
                "text": "Invalid JSON response"
            }

            response = ask(use_llm=True)

            check(
                "Invalid Gemini output fallback",
                response.generated_by == "local"
            )
        
                # Test 16: Automatic entity filtering

        response = ask(
            question=(
                "What is the Python version "
                "of Server Alpha?"
            )
        )

        check(
            "Automatic entity and attribute filtering",
            response.status == "answered"
            and len(response.citations) == 1
            and response.citations[0].memory_id == active_id
        )

        # Test 17: Unknown entity protection

        response = ask(
            question=(
                "What is the Python version "
                "of Server A?"
            )
        )

        check(
            "Unknown entity does not return unrelated memories",
            response.status == "insufficient_knowledge"
            and response.memories_used == 0
        )

        print("\n" + "=" * 50)
        print(f"PHASE 8: {passed}/17 TESTS PASSED")
        print("=" * 50)

    finally:

        db.close()
        engine.dispose()


if __name__ == "__main__":
    run_tests()