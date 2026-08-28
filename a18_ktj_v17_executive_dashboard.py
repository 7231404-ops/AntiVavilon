#!/usr/bin/env python3

"""
A18 KTJ V1.7 Executive Dashboard

Management overview layer.

Aggregates decision history.

OPERATIONAL
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent

HISTORY = (
    ROOT /
    "data" /
    "a18_ktj_decision_history.json"
)


def load_history():

    if not HISTORY.exists():
        return []

    return json.loads(
        HISTORY.read_text(
            encoding="utf-8"
        )
    )


def build_dashboard():

    history = load_history()

    counters = {
        "OPEN": 0,
        "IN_PROGRESS": 0,
        "RESOLVED": 0,
        "ARCHIVED": 0
    }

    high_risks = []

    active_actions = []

    for item in history:

        status = item.get("status")

        if status in counters:
            counters[status] += 1

        if item.get("priority") in [
            "HIGH",
            "CRITICAL"
        ]:
            high_risks.append(item)

        if status in [
            "OPEN",
            "IN_PROGRESS"
        ]:
            active_actions.extend(
                item.get("actions", [])
            )


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "KTJ V1.7 Executive Dashboard",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "decisions":
            counters,

        "high_risks":
            len(high_risks),

        "active_actions":
            active_actions,

        "executive_status":
            "ATTENTION_REQUIRED"
            if high_risks
            else "NORMAL"
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_dashboard(),
            ensure_ascii=False,
            indent=2
        )
    )
