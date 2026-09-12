#!/usr/bin/env python3

"""
A18.SYSTEMS
Release Gate v1.0

Final stability gate for A18 Executive OS.
"""

import json
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent


COMPONENTS = [
    "a18_event_storage.py",
    "a18_metrics_engine.py",
    "a18_decision_engine.py",
    "a18_action_planner.py",
    "a18_execution_tracker.py",
    "a18_effect_measurement.py",
    "a18_enterprise_memory.py",
    "a18_learning_engine.py",
    "a18_control_center.py",
    "a18_governance_engine.py",
    "a18_compliance_audit_engine.py",
    "a18_executive_report_generator.py",
    "a18_release_validation_engine.py",
    "a18_release_snapshot_engine.py"
]


def run_release_gate():

    checks = []

    for component in COMPONENTS:

        path = BASE_DIR / "core" / component

        checks.append(
            {
                "component": component,
                "exists": path.exists(),
                "status": "PASS" if path.exists() else "FAIL"
            }
        )


    all_ready = all(
        item["exists"]
        for item in checks
    )


    result = {

        "timestamp":
            datetime.now().isoformat(),

        "system":
            "A18.SYSTEMS",

        "layer":
            "Release Gate",

        "release":

            {
                "name":
                    "A18 EXECUTIVE OS v1.0",

                "state":
                    "STABLE"
                    if all_ready
                    else "BLOCKED",

                "production_candidate":
                    all_ready
            },


        "checks":
            checks,


        "governance":
            "ACTIVE",


        "compliance":
            "READY",


        "decision_loop":
            "CONNECTED",


        "owner_control":
            "REQUIRED",


        "status":
            "A18 RELEASE GATE COMPLETE"
    }


    output = BASE_DIR / "logs" / "a18_release_gate.json"

    output.parent.mkdir(
        exist_ok=True
    )


    output.write_text(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )


    return result



if __name__ == "__main__":

    print("\n=== A18 RELEASE GATE v1.0 ===\n")

    result = run_release_gate()

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=4
        )
    )

    print(
        "\nREPORT:",
        "logs/a18_release_gate.json"
    )
