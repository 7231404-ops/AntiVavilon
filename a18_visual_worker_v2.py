#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL WORKER v2

Обработчик визуальной очереди A18.SYSTEMS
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


OUTPUT_DIR = (
    BASE_DIR /
    "storage" /
    "visuals" /
    "generated"
)

OUTPUT_DIR.mkdir(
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



def save_queue(queue):

    with open(
        QUEUE_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            queue,
            f,
            ensure_ascii=False,
            indent=2
        )



def create_result(task):

    return {

        "id":
            task["id"],

        "subject":
            task["subject"],

        "profile":
            task["profile"],

        "status":
            "completed",

        "engine":
            "A18-VISUAL-WORKER-v2",

        "provider":
            "kandinsky-ready",

        "created":
            datetime.now().isoformat(),

        "note":
            "Waiting for real image API connection"

    }



def process_task(task):

    log(
        f"PROCESS {task['id']}"
    )

    task["status"] = "processing"

    queue = load_queue()
    save_queue(queue)


    time.sleep(1)


    result = create_result(task)


    output = (
        OUTPUT_DIR /
        f"{task['id']}.json"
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


    task["status"] = "completed"
    task["updated"] = datetime.now().isoformat()
    task["result_file"] = str(output)


    log(
        f"DONE {output}"
    )


    return task



def run():

    queue = load_queue()

    changed = False


    for task in queue:

        if task.get("status") == "waiting":

            process_task(task)

            changed = True

            break


    if changed:
        save_queue(queue)

    else:
        log("NO TASKS")



if __name__ == "__main__":
    run()
