"""A18 Observability: лёгкий JSON-логгер для Foundation."""

import json
from datetime import datetime, timezone
from pathlib import Path


LOG_PATH = Path(__file__).resolve().parent.parent.parent / "logs" / "a18_foundation.log"


def log_event(event_type: str, payload: dict, correlation_id: str = "", causation_id: str = "") -> None:
    """Дописывает JSON-строку в лог-файл."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "correlation_id": correlation_id,
        "causation_id": causation_id,
        "payload": payload,
    }
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
