#!/usr/bin/env python3

"""
A18 Action Memory V1.0

Execution history and learning layer.

Stores:
- assigned actions
- responsible owners
- status changes
- results

OPERATIONAL
"""

import json
from pathlib import Path
from datetime import datetime

import a18_decision_router


ROOT = Path(__file__).resolve().parent

DB = (
    ROOT /
    "data" /
    "a18_action_memory.json"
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


def import_actions():

    memory = load()

    routed = (
        a18_decision_router
        .route_decisions()
    )

    added = []

    for task in routed["tasks"]:

        exists = any(
            x.get("source_task") == task["id"]
            for x in memory
        )

        if not exists:

            item = {

                "id":
                    len(memory) + 1,

                "source_task":
                    task["id"],

                "area":
                    task["area"],

                "problem":
                    task["problem"],

                "action":
                    task["action"],

                "owner":
                    task["owner"],

                "department":
                    task["department"],

                "status":
                    "ASSIGNED",

                "result":
                    None,

                "created":
                    datetime.now().isoformat()
            }

            memory.append(item)
            added.append(item)


    save(memory)

    return added


def update_result(
    action_id,
    status,
    result
):

    memory = load()

    for item in memory:

        if item["id"] == action_id:

            item["status"] = status
            item["result"] = result
            item["updated"] = (
                datetime.now()
                .isoformat()
            )

            save(memory)

            return item


    return {
        "error":
            "ACTION_NOT_FOUND"
    }


def report():

    memory = load()

    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Action Memory V1.0",

        "mode":
            "OPERATIONAL",

        "actions":
            len(memory),

        "status":
            {
                s:
                sum(
                    1
                    for x in memory
                    if x.get("status") == s
                )
                for s in [
                    "ASSIGNED",
                    "IN_PROGRESS",
                    "COMPLETED"
                ]
            }
    }


if __name__ == "__main__":

    print(
        json.dumps(
            report(),
            ensure_ascii=False,
            indent=2
        )
    )
