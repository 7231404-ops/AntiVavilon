#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

import json
from pathlib import Path
from datetime import datetime

from a18_kandinsky_client_v4 import generate
from a18_visual_asset_manager import save_asset


BASE_DIR = Path(__file__).parent

QUEUE_FILE = BASE_DIR / "storage" / "visual_queue.json"

GENERATED_DIR = (
    BASE_DIR
    / "storage"
    / "visuals"
    / "generated"
)

GENERATED_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


def log(text):
    print(f"[A18-WORKER] {text}", flush=True)


def load_queue():

    if not QUEUE_FILE.exists():
        return []

    with open(
        QUEUE_FILE,
        "r",
        encoding="utf-8",
    ) as f:
        return json.load(f)


def save_queue(queue):

    with open(
        QUEUE_FILE,
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(
            queue,
            f,
            ensure_ascii=False,
            indent=2,
        )


def find_task(queue):
    """
    Берёт первую задачу,
    независимо от того,
    waiting или queued.
    """

    for task in reversed(queue):

        status = str(
            task.get("status", "")
        ).lower()

        if status in (
            "waiting",
            "queued",
            "queue",
        ):
            return task

    return None


def build_prompt(task):

    return f"""
A18.SYSTEMS enterprise visualization.

Object:
{task.get("subject")}

Profile:
{task.get("profile")}

Black titanium.
Blue neon.
Industrial AI.
Kazakhstan infrastructure.
Realistic corporate technology.
No text.
"""


def process_task(task, queue):

    task_id = task["id"]

    log(f"PROCESS {task_id}")

    task["status"] = "processing"

    task["started"] = datetime.now().isoformat()

    save_queue(queue)

    prompt = build_prompt(task)

    kandinsky = generate(
        prompt,
        task_id,
    )

    asset_path = save_asset(
        task_id,
        prompt,
        kandinsky.get("image"),
    )

    result = {
        "id": task_id,
        "subject": task.get("subject"),
        "profile": task.get("profile"),
        "status": "generated",
        "created": datetime.now().isoformat(),
        "kandinsky": kandinsky,
        "asset_path": str(asset_path),
    }

    output = GENERATED_DIR / f"{task_id}.json"

    with open(
        output,
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(
            result,
            f,
            ensure_ascii=False,
            indent=2,
        )

    return output


def main():

    queue = load_queue()

    task = find_task(queue)

    if task is None:
        log("NO TASKS")
        return

    output = process_task(
        task,
        queue,
    )

    for item in queue:

        if item["id"] == task["id"]:

            item["status"] = "completed"

            item["updated"] = (
                datetime.now().isoformat()
            )

            item["result_file"] = str(output)

    save_queue(queue)

    log(f"DONE {output}")


if __name__ == "__main__":
    main()
