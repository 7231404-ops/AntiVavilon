#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL WORKER v3

Queue processor:
waiting -> processing -> completed
"""

import json
import time
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).parent

QUEUE_FILE = (
    BASE_DIR /
    "storage" /
    "visual_queue.json"
)

GENERATED_DIR = (
    BASE_DIR /
    "storage" /
    "visuals" /
    "generated"
)

GENERATED_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def log(text):
    print(
        f"[A18-WORKER] {text}",
        flush=True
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



def find_task(queue):

    waiting = [
        x for x in queue
        if x.get("status") == "waiting"
    ]

    if not waiting:
        return None

    # берём последнюю созданную задачу
    return waiting[-1]



def process_task(task):

    task_id = task["id"]

    log(
        f"PROCESS {task_id}"
    )

    task["status"] = "processing"

    task["started"] = (
        datetime.now()
        .isoformat()
    )


    queue = load_queue()
    save_queue(queue)


    time.sleep(1)


    result = {

        "id":
            task_id,

        "subject":
            task["subject"],

        "profile":
            task["profile"],

        "status":
            "generated",

        "created":
            datetime.now()
            .isoformat(),

        "note":
            "Visual asset placeholder. Kandinsky backend ready."

    }


    output = (
        GENERATED_DIR /
        f"{task_id}.json"
    )


    with open(
        output,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            result,
            f,
            ensure_ascii=False,
            indent=2
        )


    return output



def main():

    queue = load_queue()

    task = find_task(queue)


    if not task:

        log("NO TASKS")
        return


    output = process_task(task)


    for item in queue:

        if item["id"] == task["id"]:

            item["status"] = "completed"

            item["updated"] = (
                datetime.now()
                .isoformat()
            )

            item["result_file"] = str(output)


    save_queue(queue)


    log(
        f"DONE {output}"
    )



if __name__ == "__main__":
    main()
