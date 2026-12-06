import logging

from datetime import timezone

from sqlalchemy.orm import Session

from app.models.memory import Memory
from app.models.source import Source
from app.models.evidence import Evidence

from app.schemas.ingest import IngestRequest
from app.services.extraction_service import ExtractionService


logger = logging.getLogger(__name__)


class IngestionService:

    def __init__(self, db: Session):

        self.db = db
        self.extraction_service = ExtractionService()

    def validate_source(self, source_id: int):

        source = self.db.get(Source, source_id)

        if source is None:
            raise ValueError(
                f"Source with ID {source_id} does not exist"
            )

        return source

    def preview(self, request: IngestRequest) -> dict:

        self.validate_source(request.source_id)

        result = self.extraction_service.extract(
            request.text,
            mode=request.mode
        )

        return {
            **result,
            "source_id": request.source_id,
            "observed_at": request.observed_at
        }

    def ingest(self, request: IngestRequest) -> dict:

        source = self.validate_source(
            request.source_id
        )

        result = self.preview(request)

        memory_ids = []

        observed_at = (
            request.observed_at
            .astimezone(timezone.utc)
            .replace(tzinfo=None)
        )

        try:

            for item in result["memories"]:

                memory = Memory(
                    entity=item["entity"],
                    attribute=item["attribute"],
                    value=item["value"],
                    context=item["context"],
                    source_id=source.id,
                    raw_text=request.text,
                    status="pending",
                    confidence=0.0,
                    observed_at=observed_at
                )

                self.db.add(memory)
                self.db.flush()

                evidence = Evidence(
                    memory_id=memory.id,
                    source_id=source.id,
                    content=item["evidence"]
                )

                self.db.add(evidence)

                memory_ids.append(memory.id)

            self.db.commit()

        except Exception:

            self.db.rollback()

            logger.exception(
                "Memory ingestion transaction failed"
            )

            raise

        return {
            "success": True,
            "mode": result["mode"],
            "model": result["model"],
            "extracted_count": result["extracted_count"],
            "stored_count": len(memory_ids),
            "memory_ids": memory_ids,
            "message": (
                f"{len(memory_ids)} memories stored successfully"
            )
        }