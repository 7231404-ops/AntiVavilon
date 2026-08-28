#!/usr/bin/env python3

"""
A18 KTJ V1.4 Release Candidate Audit

Validation layer before RC tag.
READ_ONLY
"""

import json
from pathlib import Path

import a18_ktj_v14_health_check
import a18_ktj_v14_kpi_engine
import a18_ktj_v14_executive_report


def run_audit():

    checks = {}

    required = [
        "a18_ktj_v14_health_check.py",
        "a18_ktj_v14_kpi_engine.py",
        "a18_ktj_v14_executive_report.py",
        "a18_ktj_telegram_alert_v1_3.py",
        "data/a18_ktj_alert_journal.json"
    ]

    for item in required:
        checks[item] = Path(item).exists()

    report = (
        a18_ktj_v14_executive_report
        .build_report()
    )

    return {
        "system": "A18.SYSTEMS",
        "module": "KTJ V1.4 Release Audit",
        "mode": "READ_ONLY",
        "files": checks,
        "health": report["health"]["status"],
        "priority": report["kpi"]["priority"],
        "executive_score": report["kpi"]["executive_score"],
        "decision": report["decision"]["state"],
        "release_candidate": all(checks.values())
    }


if __name__ == "__main__":

    print(
        json.dumps(
            run_audit(),
            ensure_ascii=False,
            indent=2
        )
    )
