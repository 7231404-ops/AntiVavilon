# -*- coding: utf-8 -*-

"""
A18 VISUAL QUEUE CLEANUP

Очистка зависших визуальных задач
"""

import json
from pathlib import Path
from datetime import datetime, timedelta


QUEUE_FILE = Path(
    "storage/visual_queue.json"
)


MAX_WAIT_MINUTES = 30


def cleanup():

    if not QUEUE_FILE.exists():
        return


    with open(
        QUEUE_FILE,
        "r",
        encoding="utf-8"
    ) as f:
        queue = json.load(f)


    now = datetime.now()

    result = []


    for item in queue:

        if item.get("status") == "waiting":

            created = datetime.fromisoformat(
                item["created"]
            )

            age = now - created


            if age > timedelta(
                minutes=MAX_WAIT_MINUTES
            ):
                print(
                    "[CLEANUP] REMOVE",
                    item["id"]
                )
                continue


        result.append(item)


    with open(
        QUEUE_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            result,
            f,
            ensure_ascii=False,
            indent=2
        )


if __name__ == "__main__":

    cleanup()

    print(
        "[A18-CLEANUP] DONE"
    )
