#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL WORKER v1.0

Обработчик очереди визуальных задач A18.SYSTEMS

Статусы:
waiting
processing
completed
error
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


VISUAL_DIR = (
    BASE_DIR /
    "storage" /
    "visuals" /
    "v12"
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



def update_status(
        task_id,
        status
):

    queue = load_queue()

    for item in queue:

        if item["id"] == task_id:

            item["status"] = status

            item["updated"] = (
                datetime.now()
                .isoformat()
            )


    save_queue(queue)



def load_visual_job(task_id):

    path = (
        VISUAL_DIR /
        f"{task_id}.json"
    )

    if not path.exists():

        raise FileNotFoundError(
            str(path)
        )


    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)



def process_task(task):

    task_id = task["id"]

    log(
        f"PROCESS {task_id}"
    )


    update_status(
        task_id,
        "processing"
    )


    try:

        job = load_visual_job(
            task_id
        )


        result = {

            "id":
                task_id,

            "status":
                "completed",

            "generated_at":
                datetime.now()
                .isoformat(),

            "prompt":
                job["job"]["prompt"],

            "note":
                "Ready for Kandinsky backend"

        }


        output = (
            OUTPUT_DIR /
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


        update_status(
            task_id,
            "completed"
        )


        log(
            f"DONE {output}"
        )


    except Exception as e:


        update_status(
            task_id,
            "error"
        )


        log(
            f"ERROR {e}"
        )



def worker_once():

    queue = load_queue()


    for task in queue:

        if task.get("status") == "waiting":

            process_task(
                task
            )

            return True


    log(
        "NO TASKS"
    )

    return False



if __name__ == "__main__":

    worker_once()
