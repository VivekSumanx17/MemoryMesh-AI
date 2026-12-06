from app.models.decision_log import DecisionLog


class AuditService:

    @staticmethod
    def log_decision(
        db,
        decision,
        previous_status,
        new_status
    ):

        log = DecisionLog(
            memory_id=decision.memory_id,

            related_memory_id=(
                decision.related_memory_id
            ),

            action=decision.action.value,

            confidence=decision.confidence,

            reason=decision.reason,

            previous_status=getattr(
                previous_status,
                "value",
                previous_status
            ),

            new_status=getattr(
                new_status,
                "value",
                new_status
            )
        )

        db.add(log)

        db.flush()

        return log

    @staticmethod
    def get_logs(db, limit=100):

        return (
            db.query(DecisionLog)
            .order_by(DecisionLog.id.desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def get_memory_history(db, memory_id):

        return (
            db.query(DecisionLog)
            .filter(
                DecisionLog.memory_id == memory_id
            )
            .order_by(DecisionLog.id.asc())
            .all()
        )