import sys
import os
from datetime import datetime, timezone

# Гарантируем видимость пакета core
sys.path.insert(0, os.path.abspath("."))

from core.decision_evidence import Evidence, Decision, DecisionStatus

def create_verified_evidence(rule_id: str, payload_data: dict, source_ref: str) -> Evidence:
    """
    Каноническая сборка Evidence для A18 CORE v1.0.
    Поля: id, source, timestamp, payload, sha256.
    """
    ts = datetime.now(timezone.utc).isoformat()
    calculated_sha256 = Evidence.compute_hash(payload_data)
    evidence_id = f"EVD-{rule_id}-{calculated_sha256[:8]}"
    
    ev = Evidence(
        id=evidence_id,
        source=source_ref,
        timestamp=ts,
        payload=payload_data,
        sha256=calculated_sha256
    )
    return ev

if __name__ == "__main__":
    test_payload = {"speed": 4.2, "unit": "km/h", "zone": "territory_of_TS"}
    ev = create_verified_evidence("BOT-20.5", test_payload, "Инструкция стр.62")
    print("Evidence PASS:", ev.id, ev.sha256)
