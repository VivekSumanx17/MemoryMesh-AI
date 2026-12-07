# MemoryMesh AI Architecture

## Processing Pipeline

1. Receive unstructured knowledge.
2. Extract structured memories using Gemini.
3. Store incoming knowledge as pending.
4. Detect duplicates and contradictions.
5. Evaluate confidence and evidence.
6. Execute conflict-resolution decisions.
7. Preserve historical knowledge and audit records.
8. Retrieve trusted knowledge through search.
9. Generate grounded AI assistant responses.

## Main Components

- FastAPI REST API
- Gemini knowledge extraction
- Conflict detection engine
- Decision engine
- Temporal reasoning service
- Knowledge graph service
- Hybrid search service
- AI assistant service
- React dashboard
- SQLAlchemy persistence layer

## Data Integrity

Disputed, rejected, quarantined and pending memories
are excluded from normal trusted-memory retrieval.

Historical records preserve previous knowledge.
