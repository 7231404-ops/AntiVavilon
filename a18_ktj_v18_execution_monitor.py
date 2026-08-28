#!/usr/bin/env python3

"""
A18 KTJ V1.8 Execution Monitor

Monitors execution tasks.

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


def save(data):

    DB.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


def check_tasks():

    tasks = load()

    today = datetime.now().date()

    result = {
        "OPEN": 0,
        "IN_PROGRESS": 0,
        "COMPLETED": 0,
        "OVERDUE": 0
    }

    overdue = []

    for task in tasks:

        status = task.get("status")

        deadline = task.get("deadline")

        if status in result:
            result[status] += 1

        if (
            status != "COMPLETED"
            and deadline
        ):

            deadline_date = datetime.strptime(
                deadline,
                "%Y-%m-%d"
            ).date()

            if deadline_date < today:

                task["status"] = "OVERDUE"

                result["OVERDUE"] += 1

                overdue.append(task)


    save(tasks)

    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "KTJ V1.8 Execution Monitor",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "summary":
            result,

        "overdue_tasks":
            overdue,

        "execution_status":
            "ATTENTION_REQUIRED"
            if overdue
            else "NORMAL"
    }


if __name__ == "__main__":

    print(
        json.dumps(
            check_tasks(),
            ensure_ascii=False,
            indent=2
        )
    )
