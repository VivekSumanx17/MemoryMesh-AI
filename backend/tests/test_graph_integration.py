from types import SimpleNamespace

from app.core.database import SessionLocal
from app.services.graph_service import (
    build_graph,
    get_knowledge_graph,
)


def run_tests():

    memories = []

    for i, (value, status) in enumerate([
        ("3.12", "active"),
        ("3.10", "historical"),
        ("3.9", "disputed"),
    ], start=1):

        memories.append(
            SimpleNamespace(
                id=i,
                entity="Test Server",
                attribute="python_version",
                value=value,
                context="production",
                status=status,
                confidence=0.8,
                valid_from=None,
                valid_to=None,
                source_id=1,
            )
        )

    graph = build_graph(memories)

    assert graph.total_nodes == 6
    print("PASS: Graph node generation")

    assert graph.total_edges == 7
    print("PASS: Graph edge generation")

    relationships = {
        edge.relationship for edge in graph.edges
    }

    assert "CURRENT_VALUE" in relationships
    print("PASS: Active knowledge")

    assert "PREVIOUS_VALUE" in relationships
    print("PASS: Historical knowledge")

    assert "DISPUTED_VALUE" in relationships
    print("PASS: Disputed knowledge")

    assert "REPORTED_BY" in relationships
    print("PASS: Source relationship")

    node_ids = {node.id for node in graph.nodes}

    for edge in graph.edges:
        assert edge.source in node_ids
        assert edge.target in node_ids

    print("PASS: Graph integrity")

    db = SessionLocal()

    try:
        stored_graph = get_knowledge_graph(db)

        print("Database nodes:", stored_graph.total_nodes)
        print("Database edges:", stored_graph.total_edges)

        active_graph = get_knowledge_graph(
            db,
            include_history=False,
        )

        for node in active_graph.nodes:
            if node.type == "memory":
                assert node.properties["status"] == "active"

        print("PASS: Active knowledge filtering")
        print("PASS: Database integration")

    finally:
        db.close()

    print("\nPHASE 6: ALL TESTS PASSED")


if __name__ == "__main__":
    run_tests()