from app.services.audit_service import AuditService
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.memory import Memory
from app.models.source import Source
from app.models.evidence import Evidence
from app.models.memory_link import MemoryLink

from app.services.memory_matcher import MemoryMatcher
from app.services.decision_engine import DecisionEngine

from app.schemas.resolution import (
    ResolutionAction,
    ResolutionResponse
)


class ResolutionService:

    @staticmethod
    def utc_now():
        return datetime.now(timezone.utc).replace(
            tzinfo=None
        )

    @staticmethod
    def get_source_reliability(db, memory):

        source = db.get(
            Source,
            memory.source_id
        )

        if source is None:
            return 0.0

        if source.reliability is None:
            return 0.5

        return source.reliability

    @staticmethod
    def get_evidence_scores(db, memory):

        evidence_records = (
            db.query(Evidence)
            .filter(
                Evidence.memory_id == memory.id
            )
            .all()
        )

        scores = []

        for evidence in evidence_records:

            content = str(
                evidence.content or ""
            ).strip()

            if not content:
                scores.append(0.0)

            elif (
                str(memory.value).strip().lower()
                in content.lower()
            ):
                scores.append(0.75)

            else:
                scores.append(0.30)

        return scores

    @staticmethod
    def count_independent_sources(db, incoming):

        related = MemoryMatcher.find_related_memories(
            db,
            incoming
        )

        matching_ids = [
            memory.id
            for memory in related
            if memory.status == "active"
            and MemoryMatcher.is_duplicate(
                incoming,
                memory
            )
        ]

        if not matching_ids:
            return 0

        records = (
            db.query(Evidence)
            .filter(
                Evidence.memory_id.in_(
                    matching_ids
                )
            )
            .all()
        )

        source_ids = {
            record.source_id
            for record in records
            if record.source_id is not None
            and record.source_id != incoming.source_id
            and str(record.content or "").strip()
        }

        return len(source_ids)

    @staticmethod
    def create_link(
        db,
        incoming_id,
        existing_id,
        relationship
    ):

        if existing_id is None:
            return

        link = MemoryLink(
            from_memory_id=incoming_id,
            to_memory_id=existing_id,
            relationship=relationship
        )

        db.add(link)

    @classmethod
    def apply_decision(
        cls,
        db,
        incoming,
        existing,
        decision
    ):

        incoming.confidence = decision.confidence

        action = decision.action

        effective_date = (
            incoming.observed_at
            or cls.utc_now()
        )

        # ADD

        if action == ResolutionAction.ADD:

            incoming.status = "active"

            incoming.valid_from = effective_date

            incoming.valid_to = None

        # MERGE

        elif action == ResolutionAction.MERGE:

            incoming.status = "rejected"

            if existing is not None:

                existing.confidence = max(
                    existing.confidence or 0.0,
                    incoming.confidence
                )

                cls.create_link(
                    db,
                    incoming.id,
                    existing.id,
                    "duplicates"
                )

        # UPDATE

        elif action == ResolutionAction.UPDATE:

            if existing is None:
                raise ValueError(
                    "UPDATE requires an existing memory."
                )

            existing.status = "historical"

            existing.valid_to = effective_date

            incoming.status = "active"

            incoming.valid_from = effective_date

            incoming.valid_to = None

            cls.create_link(
                db,
                incoming.id,
                existing.id,
                "supersedes"
            )

        # DISPUTE

        elif action == ResolutionAction.DISPUTE:

            incoming.status = "disputed"

            cls.create_link(
                db,
                incoming.id,
                decision.related_memory_id,
                "contradicts"
            )

        # QUARANTINE

        elif action == ResolutionAction.QUARANTINE:

            incoming.status = "quarantined"

        # REJECT

        elif action == ResolutionAction.REJECT:

            incoming.status = "rejected"

        else:

            raise ValueError(
                f"Unsupported action: {action}"
            )

        db.flush()

    @classmethod
    def process_memory(cls, db, incoming):

            previous_status = incoming.status

            existing = MemoryMatcher.find_active_memory(
                db,
                incoming
            )

            reliability = cls.get_source_reliability(
                db,
                incoming
            )

            evidence_scores = cls.get_evidence_scores(
                db,
                incoming
            )

            independent_sources = (
                cls.count_independent_sources(
                    db,
                    incoming
                )
            )

            decision = DecisionEngine.decide(
                incoming=incoming,
                existing=existing,
                source_reliability=reliability,
                evidence_scores=evidence_scores,
                independent_source_count=independent_sources,
                raw_text=incoming.raw_text
            )

            cls.apply_decision(
                db,
                incoming,
                existing,
                decision
            )

            AuditService.log_decision(
                db=db,
                decision=decision,
                previous_status=previous_status,
                new_status=incoming.status
            )

            return decision

    @classmethod
    def process_pending(
        cls,
        db: Session,
        limit: int = 100,
        commit: bool = True
    ):

        decisions = []

        try:

            pending_memories = (
                db.query(Memory)
                .filter(
                    Memory.status == "pending"
                )
                .order_by(Memory.id.asc())
                .limit(limit)
                .all()
            )

            for incoming in pending_memories:

                decision = cls.process_memory(
                    db,
                    incoming
                )

                decisions.append(decision)

            if commit:
                db.commit()
            else:
                db.rollback()

            return ResolutionResponse(
                processed=len(decisions),
                decisions=decisions
            )

        except Exception:

            db.rollback()

            raise