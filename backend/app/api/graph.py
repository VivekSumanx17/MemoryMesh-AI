from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.schemas.graph import GraphResponse
from app.services.graph_service import get_knowledge_graph


router = APIRouter(
    prefix="/api/graph",
    tags=["Knowledge Graph"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("", response_model=GraphResponse)
def read_graph(
    include_history: bool = True,
    db: Session = Depends(get_db),
):
    return get_knowledge_graph(
        db=db,
        include_history=include_history,
    )


@router.get("/entity/{entity}", response_model=GraphResponse)
def read_entity_graph(
    entity: str,
    include_history: bool = True,
    db: Session = Depends(get_db),
):
    return get_knowledge_graph(
        db=db,
        entity=entity,
        include_history=include_history,
    )


@router.get("/stats")
def graph_stats(
    db: Session = Depends(get_db),
):
    graph = get_knowledge_graph(db)

    node_types = {}
    relationship_types = {}

    for node in graph.nodes:
        node_types[node.type] = (
            node_types.get(node.type, 0) + 1
        )

    for edge in graph.edges:
        relationship_types[edge.relationship] = (
            relationship_types.get(
                edge.relationship, 0
            ) + 1
        )

    return {
        "total_nodes": graph.total_nodes,
        "total_edges": graph.total_edges,
        "node_types": node_types,
        "relationship_types": relationship_types,
    }