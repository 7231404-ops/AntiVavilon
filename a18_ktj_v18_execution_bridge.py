#!/usr/bin/env python3

"""
A18 KTJ V1.8 Execution Bridge

Connects decision history
with execution tracker.

OPERATIONAL
"""

import json
from datetime import datetime

import a18_ktj_v17_decision_history
import a18_ktj_v18_execution_tracker


def create_execution_from_decision():

    history = (
        a18_ktj_v17_decision_history
        .load_history()
    )

    created = []

    for item in history:

        if item.get("status") in [
            "OPEN",
            "IN_PROGRESS"
        ]:

            task = (
                a18_ktj_v18_execution_tracker
                .create_task(
                    decision_id=item["id"],
                    owner="DEPOT_MANAGER",
                    deadline="2026-08-10",
                    action=item["actions"]
                )
            )

            created.append(task)


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "KTJ V1.8 Execution Bridge",

        "time":
            datetime.now().isoformat(),

        "mode":
            "OPERATIONAL",

        "created_tasks":
            len(created),

        "tasks":
            created
    }


if __name__ == "__main__":

    print(
        json.dumps(
            create_execution_from_decision(),
            ensure_ascii=False,
            indent=2
        )
    )
