#!/usr/bin/env python3

"""
A18 KTJ V1.6 Release Candidate Audit

Validation layer before RC1 tag.

READ_ONLY
"""

import json
from pathlib import Path

import a18_ktj_v15_intelligence_report
import a18_ktj_v16_decision_engine
import a18_ktj_v16_executive_decision_report


def run_audit():

    required = [
        "a18_ktj_v15_trend_engine.py",
        "a18_ktj_v15_forecast_engine.py",
        "a18_ktj_v15_intelligence_report.py",
        "a18_ktj_v16_decision_engine.py",
        "a18_ktj_v16_executive_decision_report.py",
        "a18_ktj_v14_kpi_engine.py",
        "data/a18_ktj_alert_journal.json"
    ]

    files = {}

    for item in required:
        files[item] = Path(item).exists()


    decision_report = (
        a18_ktj_v16_executive_decision_report
        .build_report()
    )


    return {

        "system": "A18.SYSTEMS",

        "module":
            "KTJ V1.6 Release Audit",

        "mode":
            "READ_ONLY",

        "files":
            files,

        "decision":
            decision_report["decision"]["decision"],

        "priority":
            decision_report["signals"]["priority"],

        "status":
            decision_report["status"],

        "release_candidate":
            all(files.values())
    }


if __name__ == "__main__":

    print(
        json.dumps(
            run_audit(),
            ensure_ascii=False,
            indent=2
        )
    )
