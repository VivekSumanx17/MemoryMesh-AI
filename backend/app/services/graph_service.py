from sqlalchemy.orm import Session

from app.models.memory import Memory
from app.schemas.graph import (
    GraphNode,
    GraphEdge,
    GraphResponse,
)


def normalize(value):
    return str(value).strip().casefold()


def status_value(status):
    return getattr(status, "value", status)


def build_graph(memories) -> GraphResponse:

    nodes = {}
    edges = {}

    def add_node(node_id, label, node_type, properties=None):
        if node_id not in nodes:
            nodes[node_id] = GraphNode(
                id=node_id,
                label=str(label),
                type=node_type,
                properties=properties or {},
            )

    def add_edge(source, target, relationship, properties=None):
        edge_id = f"{source}|{relationship}|{target}"

        edges[edge_id] = GraphEdge(
            id=edge_id,
            source=source,
            target=target,
            relationship=relationship,
            properties=properties or {},
        )

    for memory in memories:

        entity_id = f"entity:{normalize(memory.entity)}"

        attribute_id = (
            f"{entity_id}:attribute:"
            f"{normalize(memory.attribute)}:"
            f"{normalize(memory.context)}"
        )

        memory_id = f"memory:{memory.id}"
        status = status_value(memory.status)

        add_node(
            entity_id,
            memory.entity,
            "entity",
        )

        add_node(
            attribute_id,
            memory.attribute,
            "attribute",
            {"context": memory.context},
        )

        add_node(
            memory_id,
            memory.value,
            "memory",
            {
                "memory_id": memory.id,
                "status": status,
                "confidence": memory.confidence,
                "context": memory.context,
                "valid_from": memory.valid_from,
                "valid_to": memory.valid_to,
            },
        )

        add_edge(
            entity_id,
            attribute_id,
            "HAS_ATTRIBUTE",
        )

        relationship = {
            "active": "CURRENT_VALUE",
            "historical": "PREVIOUS_VALUE",
            "disputed": "DISPUTED_VALUE",
            "pending": "PENDING_VALUE",
            "quarantined": "QUARANTINED_VALUE",
            "rejected": "REJECTED_VALUE",
        }.get(status, "HAS_VALUE")

        add_edge(
            attribute_id,
            memory_id,
            relationship,
        )

        source_id = getattr(memory, "source_id", None)

        if source_id is not None:
            source_node_id = f"source:{source_id}"

            add_node(
                source_node_id,
                f"Source {source_id}",
                "source",
                {"source_id": source_id},
            )

            add_edge(
                memory_id,
                source_node_id,
                "REPORTED_BY",
            )

    return GraphResponse(
        nodes=list(nodes.values()),
        edges=list(edges.values()),
        total_nodes=len(nodes),
        total_edges=len(edges),
    )


def get_knowledge_graph(
    db: Session,
    entity=None,
    include_history=True,
):

    query = db.query(Memory)

    if entity:
        query = query.filter(
            Memory.entity == entity
        )

    if not include_history:
        query = query.filter(
            Memory.status == "active"
        )

    memories = query.order_by(Memory.id).all()

    return build_graph(memories)