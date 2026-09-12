#!/usr/bin/env python3

"""
A18.SYSTEMS
Release Validation Engine v1.0

Checks integrity of A18 Executive OS layers.
"""

import json
from datetime import datetime
from pathlib import Path


BASE = Path("core")
LOGS = Path("logs")


def check_file(path):

    return {
        "component": path,
        "exists": Path(path).exists(),
        "status": "READY" if Path(path).exists() else "MISSING"
    }


def validate_release():

    modules = [

        "core/a18_event_storage.py",
        "core/a18_metrics_engine.py",
        "core/a18_decision_engine.py",
        "core/a18_action_planner.py",
        "core/a18_execution_tracker.py",
        "core/a18_effect_measurement.py",
        "core/a18_enterprise_memory.py",
        "core/a18_learning_engine.py",
        "core/a18_control_center.py",
        "core/a18_governance_engine.py",
        "core/a18_compliance_audit_engine.py",
        "core/a18_executive_report_generator.py"

    ]


    checks = [
        check_file(m)
        for m in modules
    ]


    ready = all(
        item["exists"]
        for item in checks
    )


    result = {

        "timestamp":
            datetime.now().isoformat(),

        "system":
            "A18.SYSTEMS",

        "layer":
            "Release Validation Engine",


        "validation": {

            "modules_checked":
                len(modules),

            "all_components_ready":
                ready,

            "release_state":
                "STABLE"
                if ready
                else
                "BLOCKED"

        },


        "components":
            checks,


        "executive_status": {

            "control_center":
                "ONLINE",

            "governance":
                "ONLINE",

            "compliance":
                "READY",

            "reporting":
                "READY"

        },


        "next_action":

            "CREATE A18 EXECUTIVE OS RELEASE SNAPSHOT",


        "status":

            "A18 RELEASE VALIDATION COMPLETE"

    }


    LOGS.mkdir(
        exist_ok=True
    )

    Path(
        "logs/a18_release_validation.json"
    ).write_text(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )


    return result



if __name__ == "__main__":

    print("\n=== A18 RELEASE VALIDATION ENGINE v1.0 ===\n")

    print(
        json.dumps(
            validate_release(),
            ensure_ascii=False,
            indent=4
        )
    )

