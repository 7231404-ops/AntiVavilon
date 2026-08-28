#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL QUEUE v1.0

Очередь визуальных задач A18.SYSTEMS
"""

import json
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).parent

QUEUE_FILE = (
    BASE_DIR /
    "storage" /
    "visual_queue.json"
)


def load_queue():

    if not QUEUE_FILE.exists():
        return []

    with open(
        QUEUE_FILE,
        "r",
        encoding="utf-8"
    ) as f:
        return json.load(f)



def save_queue(data):

    QUEUE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        QUEUE_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )



def add_task(
        visual_id,
        subject,
        profile
):

    queue = load_queue()

    for item in queue:
        if item.get("id") == visual_id:
            return item

    task = {

        "id":
            visual_id,

        "subject":
            subject,

        "profile":
            profile,

        "status":
            "waiting",

        "created":
            datetime.now().isoformat()

    }


    queue.append(task)

    save_queue(queue)

    return task



def list_tasks():

    return load_queue()



if __name__ == "__main__":

    print(
        json.dumps(
            list_tasks(),
            ensure_ascii=False,
            indent=2
        )
    )
