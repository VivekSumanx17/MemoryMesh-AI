from sqlalchemy import func, or_

from app.models.memory import Memory
from app.models.memory_link import MemoryLink
from app.schemas.search import SearchResult, SearchResponse
from app.services.temporal_service import normalize_datetime
from app.services.embedding_service import get_semantic_scores
from app.services.ranking_service import (
    keyword_score,
    lexical_score,
    rank_score,
)


def memory_text(memory):
    return " ".join(
        str(value or "").replace("_", " ")
        for value in [
            memory.entity,
            memory.attribute,
            memory.value,
            memory.context,
            memory.raw_text
        ]
    )


def make_result(memory, keyword, semantic, relevance, match_type):
    return SearchResult(
        memory_id=memory.id,
        entity=memory.entity,
        attribute=memory.attribute,
        value=memory.value,
        context=memory.context,
        status=memory.status,
        source_id=memory.source_id,
        confidence=memory.confidence or 0.0,
        keyword_score=round(keyword, 4),
        semantic_score=(
            round(semantic, 4)
            if semantic is not None else None
        ),
        relevance_score=rank_score(
            relevance,
            memory.confidence,
            memory.status
        ),
        match_type=match_type,
        valid_from=memory.valid_from,
        valid_to=memory.valid_to
    )


def search_memories(db, request):
    statuses = ["active"]

    if request.include_history or request.as_of:
        statuses.append("historical")

    query = db.query(Memory).filter(
        Memory.status.in_(statuses),
        func.coalesce(Memory.confidence, 0.0)
        >= request.min_confidence
    )

    for field in ["entity", "attribute", "context"]:
        value = getattr(request, field)

        if value:
            query = query.filter(
                func.lower(getattr(Memory, field))
                == value.strip().lower()
            )

    if request.as_of:
        as_of = normalize_datetime(request.as_of)

        query = query.filter(
            Memory.valid_from.isnot(None),
            Memory.valid_from <= as_of,
            or_(
                Memory.valid_to.is_(None),
                Memory.valid_to > as_of
            )
        )

    memories = query.order_by(Memory.id).all()
    texts = [memory_text(memory) for memory in memories]

    semantic_scores = None
    effective_mode = request.mode
    warning = None

    if request.mode in ("semantic", "hybrid"):
        try:
            semantic_scores = get_semantic_scores(
                request.query,
                texts
            )

            if semantic_scores is None:
                effective_mode = "lexical"
                warning = (
                    "Embeddings not configured. "
                    "Using local lexical search."
                )

        except Exception:
            effective_mode = "lexical"
            warning = (
                "Embedding service unavailable. "
                "Using local lexical search."
            )

    results = []

    for index, memory in enumerate(memories):
        keyword = keyword_score(
            request.query,
            texts[index]
        )

        semantic = (
            semantic_scores[index]
            if semantic_scores is not None else None
        )

        if effective_mode == "keyword":
            relevance = keyword

        elif effective_mode == "lexical":
            relevance = lexical_score(
                request.query,
                texts[index]
            )

        elif effective_mode == "semantic":
            relevance = semantic

        else:
            relevance = (
                0.5 * keyword
                + 0.5 * semantic
            )

        if relevance <= 0:
            continue

        if effective_mode == "semantic" and relevance < 0.5:
            continue

        if effective_mode == "hybrid" and keyword == 0:
            if semantic < 0.5:
                continue

        results.append(
            make_result(
                memory,
                keyword,
                semantic,
                relevance,
                "direct"
            )
        )

    results.sort(
        key=lambda item: (
            item.relevance_score,
            item.confidence,
            item.memory_id
        ),
        reverse=True
    )

    if request.include_related and results:
        selected = results[:request.limit]
        matched_ids = {item.memory_id for item in results}

        seed_ids = [item.memory_id for item in selected]
        entities = {
            item.entity.strip().casefold()
            for item in selected
        }

        links = db.query(MemoryLink).filter(
            or_(
                MemoryLink.from_memory_id.in_(seed_ids),
                MemoryLink.to_memory_id.in_(seed_ids)
            )
        ).all()

        linked_ids = set()

        for link in links:
            linked_ids.add(link.from_memory_id)
            linked_ids.add(link.to_memory_id)

        for memory in memories:
            if memory.id in matched_ids:
                continue

            related = (
                memory.entity.strip().casefold() in entities
                or memory.id in linked_ids
            )

            if related:
                results.append(
                    make_result(
                        memory,
                        0.0,
                        None,
                        0.2,
                        "related"
                    )
                )

        results.sort(
            key=lambda item: (
                item.match_type == "direct",
                item.relevance_score,
                item.confidence,
                item.memory_id
            ),
            reverse=True
        )

    results = results[:request.limit]

    return SearchResponse(
        query=request.query,
        mode=request.mode,
        effective_mode=effective_mode,
        count=len(results),
        results=results,
        warning=warning
    )
