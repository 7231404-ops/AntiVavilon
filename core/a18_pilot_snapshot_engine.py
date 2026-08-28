import json
from datetime import datetime, timezone
from pathlib import Path


REPORT = Path("logs/a18_pilot_snapshot.json")


def create_snapshot():

    snapshot = {
        "timestamp": datetime.now(timezone.utc).isoformat(),

        "system": "A18.SYSTEMS",
        "layer": "Pilot Snapshot Engine",

        "snapshot": {
            "type": "T0_INITIAL_BASELINE",
            "stage": "PILOT_START",
            "baseline_source": "A18_BASELINE_DATA_COLLECTOR_v1.0.1",
            "evidence_source": "A18_PILOT_EVIDENCE_COLLECTOR_v1.0"
        },

        "kpi_state": {
            "operational_metrics": "CAPTURE_READY",
            "economic_metrics": "WAITING_REAL_DATA",
            "process_metrics": "CAPTURE_READY"
        },

        "comparison_model": {
            "before_state": "RECORDED",
            "after_state": "PENDING",
            "effect_measurement": "CONNECTED"
        },

        "owner_control": {
            "required": True,
            "decision": "APPROVE PILOT SNAPSHOT"
        },

        "next_action": "START PILOT MEASUREMENT",

        "status": "A18 PILOT SNAPSHOT READY"
    }

    REPORT.parent.mkdir(exist_ok=True)

    REPORT.write_text(
        json.dumps(snapshot, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n=== A18 PILOT SNAPSHOT ENGINE v1.0 ===\n")
    print(json.dumps(snapshot, indent=4, ensure_ascii=False))
    print(f"\nREPORT: {REPORT}")


if __name__ == "__main__":
    create_snapshot()
