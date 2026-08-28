"""A18 Events: валидация payload по типу события."""

from typing import Any


REQUIRED_FIELDS: dict[str, set[str]] = {
    "COMM.RECEIVED": {"comm_id", "source", "text"},
    "DECISION.CREATED": {"decision_id", "comm_id", "rationale"},
    "TASK.CREATED": {"task_id", "decision_id", "description"},
    "TASK.STARTED": {"task_id"},
    "EVIDENCE.CREATED": {"evidence_id", "task_id"},
    "VERIFICATION.REQUESTED": {"verification_id", "evidence_id", "policy"},
    "VERIFICATION.PASSED": {"verification_id", "evidence_id"},
    "VERIFICATION.FAILED": {"verification_id", "evidence_id", "reason"},
    "TASK.COMPLETED": {"task_id"},
    "RISK.CLOSED": {"risk_id"},
}

STRING_FIELDS = {
    "comm_id", "source", "text", "decision_id", "rationale",
    "task_id", "description", "evidence_id", "verification_id",
    "policy", "reason", "risk_id",
}


def validate_payload(event_type: str, payload: Any) -> list[str]:
    errors: list[str] = []

    if event_type not in REQUIRED_FIELDS:
        return [f"Unknown event type: {event_type}"]

    if not isinstance(payload, dict):
        return [f"Payload must be dict, got {type(payload).__name__}"]

    required = REQUIRED_FIELDS[event_type]
    for field in required:
        if field not in payload:
            errors.append(f"Missing required field: {field}")

    for field in required:
        if field in payload and field in STRING_FIELDS:
            if not isinstance(payload[field], str) or len(payload[field].strip()) == 0:
                errors.append(f"Field '{field}' must be a non-empty string")

    return errors


def is_payload_valid(event_type: str, payload: dict) -> bool:
    return not validate_payload(event_type, payload)
