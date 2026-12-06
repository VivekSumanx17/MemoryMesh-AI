from datetime import datetime, timezone


class ConfidenceEngine:

    SOURCE_WEIGHT = 0.40
    EVIDENCE_WEIGHT = 0.30
    CORROBORATION_WEIGHT = 0.20
    RECENCY_WEIGHT = 0.10

    @staticmethod
    def clamp(value):
        return max(0.0, min(1.0, float(value)))

    @classmethod
    def source_score(cls, reliability):
        if reliability is None:
            return 0.5

        return cls.clamp(reliability)

    @classmethod
    def evidence_score(cls, evidence_scores):
        if not evidence_scores:
            return 0.0

        scores = [
            cls.clamp(score)
            for score in evidence_scores
        ]

        return sum(scores) / len(scores)

    @classmethod
    def corroboration_score(
        cls,
        independent_source_count
    ):
        return cls.clamp(
            independent_source_count / 3
        )

    @classmethod
    def recency_score(cls, observed_at):

        if observed_at is None:
            return 0.5

        if observed_at.tzinfo is None:
            observed_at = observed_at.replace(
                tzinfo=timezone.utc
            )

        now = datetime.now(timezone.utc)

        age_days = (
            now - observed_at
        ).total_seconds() / 86400

        if age_days < 0:
            return 0.0

        if age_days <= 7:
            return 1.0

        if age_days <= 30:
            return 0.8

        if age_days <= 90:
            return 0.6

        if age_days <= 365:
            return 0.4

        return 0.2

    @classmethod
    def calculate(
        cls,
        source_reliability=0.5,
        evidence_scores=None,
        independent_source_count=0,
        observed_at=None
    ):

        source = cls.source_score(
            source_reliability
        )

        evidence = cls.evidence_score(
            evidence_scores
        )

        corroboration = cls.corroboration_score(
            independent_source_count
        )

        recency = cls.recency_score(
            observed_at
        )

        confidence = (
            source * cls.SOURCE_WEIGHT
            + evidence * cls.EVIDENCE_WEIGHT
            + corroboration * cls.CORROBORATION_WEIGHT
            + recency * cls.RECENCY_WEIGHT
        )

        return round(
            cls.clamp(confidence),
            4
        )

    @staticmethod
    def confidence_level(score):

        if score >= 0.85:
            return "very_high"

        if score >= 0.70:
            return "high"

        if score >= 0.50:
            return "medium"

        if score >= 0.30:
            return "low"

        return "very_low"