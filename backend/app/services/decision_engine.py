from app.schemas.resolution import (
    ResolutionAction,
    ResolutionDecision
)

from app.services.confidence_engine import ConfidenceEngine

from app.services.conflict_detector import (
    ConflictDetector,
    ConflictType
)


class DecisionEngine:

    MIN_CONFIDENCE = 0.30
    ACCEPT_CONFIDENCE = 0.50
    UPDATE_CONFIDENCE = 0.70
    MIN_UPDATE_EVIDENCE = 0.70

    @classmethod
    def decide(
        cls,
        incoming,
        existing=None,
        source_reliability=0.5,
        evidence_scores=None,
        independent_source_count=0,
        raw_text=None
    ):

        confidence = ConfidenceEngine.calculate(
            source_reliability=source_reliability,
            evidence_scores=evidence_scores,
            independent_source_count=independent_source_count,
            observed_at=getattr(
                incoming,
                "observed_at",
                None
            )
        )

        evidence_strength = ConfidenceEngine.evidence_score(
            evidence_scores
        )

        conflict = ConflictDetector.detect(
            incoming=incoming,
            existing=existing,
            raw_text=raw_text
        )

        conflict_type = conflict.conflict_type

        related_id = conflict.existing_memory_id

        def result(action, reason):

            return ResolutionDecision(
                memory_id=incoming.id,
                action=action,
                related_memory_id=related_id,
                confidence=confidence,
                reason=reason
            )

        # Rule 1: Invalid information

        if conflict_type == ConflictType.INVALID:

            return result(
                ResolutionAction.REJECT,
                "Invalid memory fields."
            )

        # Rule 2: Very weak information

        if confidence < cls.MIN_CONFIDENCE:

            return result(
                ResolutionAction.QUARANTINE,
                "Confidence is too low."
            )

        # Rule 3: New knowledge

        if conflict_type == ConflictType.NEW:

            if confidence >= cls.ACCEPT_CONFIDENCE:

                return result(
                    ResolutionAction.ADD,
                    "New knowledge with sufficient confidence."
                )

            return result(
                ResolutionAction.QUARANTINE,
                "New knowledge requires stronger evidence."
            )

        # Rule 4: Duplicate knowledge

        if conflict_type == ConflictType.DUPLICATE:

            if confidence >= cls.ACCEPT_CONFIDENCE:

                return result(
                    ResolutionAction.MERGE,
                    "Duplicate knowledge with supporting evidence."
                )

            return result(
                ResolutionAction.QUARANTINE,
                "Duplicate claim has insufficient confidence."
            )

        # Rule 5: Outdated information

        if conflict_type == ConflictType.OUTDATED:

            return result(
                ResolutionAction.DISPUTE,
                "Older information cannot replace current knowledge."
            )

        # Rule 6: Possible knowledge update

        if conflict_type == ConflictType.UPDATE_CANDIDATE:

            existing_confidence = float(
                getattr(existing, "confidence", 0.5)
                or 0.5
            )

            incoming_date = ConflictDetector.normalize_datetime(
                getattr(incoming, "observed_at", None)
            )

            existing_date = ConflictDetector.normalize_datetime(
                getattr(existing, "observed_at", None)
            )

            is_newer = (
                incoming_date is not None
                and existing_date is not None
                and incoming_date > existing_date
            )

            if (
                confidence >= cls.UPDATE_CONFIDENCE
                and evidence_strength >= cls.MIN_UPDATE_EVIDENCE
                and confidence >= existing_confidence
                and is_newer
            ):

                return result(
                    ResolutionAction.UPDATE,
                    "Newer update with sufficient confidence and evidence."
                )

            return result(
                ResolutionAction.DISPUTE,
                "Possible update requires stronger evidence or temporal validation."
            )

        # Rule 7: Contradictory information

        if conflict_type == ConflictType.CONTRADICTION:

            return result(
                ResolutionAction.DISPUTE,
                "Conflicting value without sufficient evidence of a valid update."
            )

        # Safety fallback

        return result(
            ResolutionAction.QUARANTINE,
            "Unable to determine a reliable resolution."
        )