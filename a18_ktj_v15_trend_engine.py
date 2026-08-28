#!/usr/bin/env python3

"""
A18 KTJ V1.5 Trend Engine

Historical risk trend analysis layer.
READ_ONLY
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent

JOURNAL = ROOT / "data" / "a18_ktj_alert_journal.json"


def load_alerts():

    if not JOURNAL.exists():
        return []

    data = json.loads(
        JOURNAL.read_text(
            encoding="utf-8"
        )
    )

    return data.get("alerts", [])


def calculate_trend():

    alerts = load_alerts()

    if not alerts:
        return {
            "trend": "NO_DATA",
            "direction": "UNKNOWN"
        }

    risks = [
        item.get("risk_count", 0)
        for item in alerts
    ]

    current = risks[-1]

    previous = (
        risks[-2]
        if len(risks) > 1
        else current
    )

    if current > previous:
        direction = "WORSENING"
    elif current < previous:
        direction = "IMPROVING"
    else:
        direction = "STABLE"

    return {
        "trend_points": len(risks),
        "current_risk": current,
        "previous_risk": previous,
        "direction": direction,
        "trend": "CALCULATED"
    }


def build_report():

    return {
        "system": "A18.SYSTEMS",
        "module": "KTJ V1.5 Trend Engine",
        "time": datetime.now().isoformat(),
        "mode": "READ_ONLY",
        "analysis": calculate_trend()
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_report(),
            ensure_ascii=False,
            indent=2
        )
    )
