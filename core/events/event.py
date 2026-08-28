"""A18 Events: конверт события и фабрика с причинно-следственными связями."""

import uuid
from datetime import datetime, timezone
from dataclasses import dataclass, field
from typing import Any, Optional


class EventType:
    COMM_RECEIVED = "COMM.RECEIVED"
    DECISION_CREATED = "DECISION.CREATED"
    TASK_CREATED = "TASK.CREATED"
    TASK_STARTED = "TASK.STARTED"
    EVIDENCE_CREATED = "EVIDENCE.CREATED"
    VERIFICATION_REQUESTED = "VERIFICATION.REQUESTED"
    VERIFICATION_PASSED = "VERIFICATION.PASSED"
    VERIFICATION_FAILED = "VERIFICATION.FAILED"
    TASK_COMPLETED = "TASK.COMPLETED"
    RISK_CLOSED = "RISK.CLOSED"

    ALLOWED = {
        COMM_RECEIVED, DECISION_CREATED, TASK_CREATED, TASK_STARTED,
        EVIDENCE_CREATED, VERIFICATION_REQUESTED, VERIFICATION_PASSED,
        VERIFICATION_FAILED, TASK_COMPLETED, RISK_CLOSED,
    }


@dataclass
class Event:
    event_id: str
    event_type: str
    event_version: str
    occurred_at: str
    producer: str
    correlation_id: str
    causation_id: str
    payload: dict[str, Any] = field(default_factory=dict)

    @staticmethod
    def new(
        event_type: str,
        producer: str,
        correlation_id: Optional[str] = None,
        causation_id: Optional[str] = None,
        payload: Optional[dict[str, Any]] = None,
        event_version: str = "1.0",
        event_id: Optional[str] = None,
    ) -> "Event":
        """
        Создаёт событие.
        Если переданы correlation_id/causation_id, используются они,
        иначе генерируются новые. При передаче event_id используется он.
        """
        if event_type not in EventType.ALLOWED:
            raise ValueError(f"Недопустимый event_type: {event_type}")

        now = datetime.now(timezone.utc).isoformat()
        new_event_id = event_id or str(uuid.uuid4())
        new_correlation = correlation_id or new_event_id
        new_causation = causation_id or new_event_id

        return Event(
            event_id=new_event_id,
            event_type=event_type,
            event_version=event_version,
            occurred_at=now,
            producer=producer,
            correlation_id=new_correlation,
            causation_id=new_causation,
            payload=payload or {},
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "event_type": self.event_type,
            "event_version": self.event_version,
            "occurred_at": self.occurred_at,
            "producer": self.producer,
            "correlation_id": self.correlation_id,
            "causation_id": self.causation_id,
            "payload": self.payload,
        }
