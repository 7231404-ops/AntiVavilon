#!/usr/bin/env python3

"""
A18 KTJ V1.8 Executive Execution Dashboard

Executive view of decision execution.

OPERATIONAL
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent

DB = (
    ROOT /
    "data" /
    "a18_ktj_execution_tracker.json"
)


def load():

    if not DB.exists():
        return []

    return json.loads(
        DB.read_text(
            encoding="utf-8"
        )
    )


def build_dashboard():

    tasks = load()

    status = {
        "OPEN": 0,
        "IN_PROGRESS": 0,
        "COMPLETED": 0,
        "OVERDUE": 0
    }

    owners = {}

    for task in tasks:

        current = task.get("status")

        if current in status:
            status[current] += 1

        owner = task.get("owner")

        if owner:
            owners[owner] = (
                owners.get(owner, 0) + 1
            )


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "KTJ V1.8 Executive Execution Dashboard",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "tasks":
            status,

        "owners":
            owners,

        "executive_status":
            "ATTENTION_REQUIRED"
            if status["OVERDUE"] > 0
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
