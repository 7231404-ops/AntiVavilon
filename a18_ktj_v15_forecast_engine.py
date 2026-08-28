#!/usr/bin/env python3

"""
A18 KTJ V1.5 Forecast Engine

Risk forecast layer.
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


def forecast():

    alerts = load_alerts()

    if len(alerts) < 2:
        return {
            "forecast": "INSUFFICIENT_DATA",
            "confidence": 0
        }

    risks = [
        x.get("risk_count", 0)
        for x in alerts
    ]

    delta = risks[-1] - risks[-2]

    if delta > 0:
        state = "RISK_INCREASE_EXPECTED"
    elif delta < 0:
        state = "RISK_REDUCTION_EXPECTED"
    else:
        state = "STABLE_EXPECTED"

    return {
        "forecast": state,
        "confidence": 75,
        "last_delta": delta
    }


def build_report():

    return {
        "system": "A18.SYSTEMS",
        "module": "KTJ V1.5 Forecast Engine",
        "time": datetime.now().isoformat(),
        "mode": "READ_ONLY",
        "forecast": forecast()
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_report(),
            ensure_ascii=False,
            indent=2
        )
    )
