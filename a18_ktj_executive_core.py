#!/usr/bin/env python3

"""
A18 KTJ Executive Core V1.0

Unified management intelligence layer.

Includes:
- Decision Intelligence
- Decision History
- Execution Tracking
- Monitoring
- Executive Dashboard

OPERATIONAL
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent

DECISION_DB = (
    ROOT /
    "data" /
    "a18_ktj_decision_history.json"
)

EXECUTION_DB = (
    ROOT /
    "data" /
    "a18_ktj_execution_tracker.json"
)


def load_json(path):

    if not path.exists():
        return []

    return json.loads(
        path.read_text(
            encoding="utf-8"
        )
    )


def executive_summary():

    decisions = load_json(
        DECISION_DB
    )

    tasks = load_json(
        EXECUTION_DB
    )

    decision_status = {}

    for item in decisions:

        status = item.get(
            "status",
            "UNKNOWN"
        )

        decision_status[status] = (
            decision_status.get(status, 0) + 1
        )


    task_status = {
        "OPEN": 0,
        "IN_PROGRESS": 0,
        "COMPLETED": 0,
        "OVERDUE": 0
    }


    for task in tasks:

        status = task.get(
            "status"
        )

        if status in task_status:
            task_status[status] += 1


    high_risk = []

    for item in decisions:

        if item.get("priority") in [
            "HIGH",
            "CRITICAL"
        ]:
            high_risk.append(item)


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "KTJ Executive Core V1.0",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",


        "decisions": {

            "total":
                len(decisions),

            "status":
                decision_status,

            "high_risk":
                len(high_risk)
        },


        "execution": {

            "total_tasks":
                len(tasks),

            "status":
                task_status
        },


        "executive_status":

            "ATTENTION_REQUIRED"
            if high_risk
            else "NORMAL"
    }


if __name__ == "__main__":

    print(
        json.dumps(
            executive_summary(),
            ensure_ascii=False,
            indent=2
        )
    )
