#!/usr/bin/env python3

"""
A18 KTJ V1.5 Release Candidate Audit

Validation layer before RC1 tag.

READ_ONLY
"""

import json
from pathlib import Path

import a18_ktj_v15_trend_engine
import a18_ktj_v15_forecast_engine
import a18_ktj_v15_intelligence_report


def run_audit():

    required = [
        "a18_ktj_v15_trend_engine.py",
        "a18_ktj_v15_forecast_engine.py",
        "a18_ktj_v15_intelligence_report.py",
        "a18_ktj_v14_kpi_engine.py",
        "data/a18_ktj_alert_journal.json"
    ]

    files = {}

    for item in required:
        files[item] = Path(item).exists()

    trend = (
        a18_ktj_v15_trend_engine
        .calculate_trend()
    )

    forecast = (
        a18_ktj_v15_forecast_engine
        .forecast()
    )

    report = (
        a18_ktj_v15_intelligence_report
        .build_report()
    )

    return {
        "system": "A18.SYSTEMS",
        "module": "KTJ V1.5 Release Audit",
        "mode": "READ_ONLY",

        "files": files,

        "trend":
            trend["trend"],

        "forecast":
            forecast["forecast"],

        "priority":
            report["executive"]["priority"],

        "executive_status":
            report["executive"]["status"],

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
