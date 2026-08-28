#!/usr/bin/env python3

"""
A18 KTJ V1.8 Execution Tracker

Tracks execution of executive decisions.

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


def create_task(
    decision_id,
    owner,
    deadline,
    action
):

    tasks = load()

    task = {

        "id":
            len(tasks) + 1,

        "decision_id":
            decision_id,

        "owner":
            owner,

        "deadline":
            deadline,

        "action":
            action,

        "status":
            "OPEN",

        "created":
            datetime.now().isoformat()
    }

    tasks.append(task)

    save(tasks)

    return task


def report():

    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "KTJ V1.8 Execution Tracker",

        "mode":
            "OPERATIONAL",

        "tasks":
            len(load())
    }


if __name__ == "__main__":

    print(
        json.dumps(
            report(),
            ensure_ascii=False,
            indent=2
        )
    )
