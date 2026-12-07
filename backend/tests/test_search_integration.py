from datetime import datetime
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.source import Source
from app.models.memory import Memory
from app.models.memory_link import MemoryLink
from app.schemas.search import SearchRequest
from app.services.search_service import search_memories
from app.services.embedding_service import cosine_similarity
from app.main import app


def run_tests():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    db = Session()

    try:
        source = Source(
            name="Search Test Source",
            source_type="system",
            reliability=0.9
        )

        db.add(source)
        db.flush()

        def add_memory(
            entity,
            attribute,
            value,
            status,
            confidence,
            context="production",
            valid_from=None,
            valid_to=None
        ):
            memory = Memory(
                entity=entity,
                attribute=attribute,
                value=value,
                status=status,
                confidence=confidence,
                context=context,
                source_id=source.id,
                valid_from=valid_from,
                valid_to=valid_to
            )

            db.add(memory)
            db.flush()
            return memory

        current = add_memory(
            "Server A", "python_version", "3.12",
            "active", 0.95,
            valid_from=datetime(2026, 12, 2)
        )

        historical = add_memory(
            "Server A", "python_version", "3.10",
            "historical", 0.9,
            valid_from=datetime(2026, 11, 1),
            valid_to=datetime(2026, 12, 2)
        )

        add_memory(
            "Server A", "python_version", "3.9",
            "disputed", 0.4
        )

        add_memory(
            "Server A", "python_version", "9.9",
            "quarantined", 0.1
        )

        add_memory(
            "Server A", "python_version", "8.8",
            "rejected", 0.1
        )

        add_memory(
            "Server A", "python_version", "7.7",
            "pending", 0.5
        )

        add_memory(
            "Server A", "operating_system", "Ubuntu",
            "active", 0.9
        )

        add_memory(
            "Server B", "python_version", "3.11",
            "active", 0.6,
            context="development"
        )

        db.add(
            MemoryLink(
                from_memory_id=current.id,
                to_memory_id=historical.id,
                relationship="SUPERSEDES"
            )
        )

        db.commit()

        def search(text, **kwargs):
            kwargs.setdefault("mode", "keyword")

            return search_memories(
                db,
                SearchRequest(query=text, **kwargs)
            )

        result = search("Python version")

        assert result.count == 2
        assert result.results[0].value == "3.12"
        print("PASS: Keyword search and relevance ranking")

        assert all(
            item.status == "active"
            for item in result.results
        )
        print("PASS: Unsafe and unprocessed memories excluded")

        result = search(
            "Python version",
            entity="server a"
        )

        assert result.count == 1
        assert result.results[0].value == "3.12"
        print("PASS: Entity filtering")

        result = search(
            "Python version",
            context="development"
        )

        assert result.count == 1
        assert result.results[0].value == "3.11"
        print("PASS: Context filtering")

        result = search(
            "Python version",
            attribute="python_version"
        )

        assert result.count == 2
        print("PASS: Attribute filtering")

        result = search(
            "Python version",
            min_confidence=0.8
        )

        assert result.count == 1
        print("PASS: Confidence filtering")

        result = search(
            "Python version",
            include_history=True
        )

        assert any(
            item.value == "3.10"
            for item in result.results
        )
        print("PASS: Historical memory retrieval")

        result = search(
            "Python version",
            entity="Server A",
            as_of=datetime(2026, 12, 1)
        )

        assert result.count == 1
        assert result.results[0].value == "3.10"
        print("PASS: Point-in-time memory retrieval")

        result = search(
            "Python version",
            entity="Server A",
            include_related=True
        )

        assert any(
            item.value == "Ubuntu"
            and item.match_type == "related"
            for item in result.results
        )
        print("PASS: Graph-related memory retrieval")

        with patch(
            "app.services.search_service.get_semantic_scores",
            return_value=None
        ):
            result = search(
                "Python release",
                mode="hybrid"
            )

            assert result.count > 0
            assert result.effective_mode == "lexical"
            assert result.warning is not None
        print("PASS: Local search fallback")

        with patch(
            "app.services.search_service.get_semantic_scores",
            return_value=[0.95]
        ):
            result = search(
                "Interpreter release",
                entity="Server A",
                attribute="python_version",
                mode="semantic"
            )

            assert result.count == 1
            assert result.effective_mode == "semantic"
            assert result.results[0].semantic_score == 0.95
        print("PASS: Semantic search integration (mocked)")

        assert cosine_similarity(
            [1.0, 0.0], [1.0, 0.0]
        ) == 1.0
        print("PASS: Cosine similarity")

        result = search("unrelatedwordxyz")
        assert result.count == 0
        print("PASS: No irrelevant keyword results")

        result = search(
            "Python version",
            limit=1
        )

        assert result.count == 1
        print("PASS: Result limit")

        assert "/api/search" in app.openapi()["paths"]
        print("PASS: Search API registration")

        print("\nALL PHASE 7 TESTS PASSED")

    finally:
        db.close()
        engine.dispose()


if __name__ == "__main__":
    run_tests()
