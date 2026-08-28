#!/usr/bin/env python3

"""
A18 KTJ V1.4 KPI Engine

Read-only executive metrics layer.
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent


JOURNAL = (
    ROOT
    / "data"
    / "a18_ktj_alert_journal.json"
)


def load_alerts():

    if not JOURNAL.exists():
        return []

    data = json.loads(
        JOURNAL.read_text(
            encoding="utf-8"
        )
    )

    return data.get(
        "alerts",
        []
    )


def build_kpi():

    alerts = load_alerts()

    risk_count = 0
    deviation_liters = 0.0
    deviation_pct = 0.0

    for item in alerts:

        risk_count += item.get(
            "risk_count",
            0
        )

        deviation_liters += item.get(
            "deviation_liters",
            0.0
        )

        deviation_pct += item.get(
            "deviation_pct",
            0.0
        )


    if risk_count == 0:
        priority = "LOW"
        status = "NORMAL"

    elif deviation_pct < 10:
        priority = "HIGH"
        status = "WARNING"

    else:
        priority = "CRITICAL"
        status = "CRITICAL"


    score = max(
        0,
        100 - abs(deviation_pct)
    )


    return {
        "module":
            "A18 KTJ V1.4 KPI Engine",

        "time":
            datetime.now().isoformat(),

        "mode":
            "READ_ONLY",

        "risk_count":
            risk_count,

        "deviation_liters":
            round(
                deviation_liters,
                2
            ),

        "deviation_pct":
            round(
                deviation_pct,
                2
            ),

        "priority":
            priority,

        "health_status":
            status,

        "executive_score":
            round(
                score,
                2
            )
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_kpi(),
            ensure_ascii=False,
            indent=2
        )
    )
