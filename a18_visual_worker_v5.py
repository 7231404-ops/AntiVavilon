#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL WORKER v5

Pipeline:

Telegram
   |
Dispatcher
   |
visual_queue.json
   |
Worker v5
   |
Kandinsky Client
   |
Asset Manager
   |
generated JSON + assets
"""


import json
import time

from pathlib import Path
from datetime import datetime


from a18_kandinsky_client_v2 import generate
from a18_visual_asset_manager import save_asset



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



def find_task(queue):

    tasks = [

        x for x in queue

        if x.get("status") == "waiting"

    ]


    if not tasks:

        return None


    return tasks[-1]



def build_prompt(task):

    return f"""
A18.SYSTEMS enterprise visualization.

Object:
{task["subject"]}

Profile:
{task["profile"]}

Black titanium.
Blue neon.
Industrial AI.
Kazakhstan infrastructure.
Realistic corporate technology.
No text.
"""



def process_task(task, queue):

    task_id = task["id"]


    log(
        f"PROCESS {task_id}"
    )


    task["status"] = "processing"

    task["started"] = (
        datetime.now()
        .isoformat()
    )


    save_queue(queue)



    prompt = build_prompt(task)



    kandinsky = generate(
        prompt,
        task_id
    )



    asset_path = save_asset(

        task_id,

        prompt,

        kandinsky.get(
            "image"
        )

    )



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


        "kandinsky":

            kandinsky,


        "asset_path":

            str(asset_path)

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

        log(
            "NO TASKS"
        )

        return



    output = process_task(

        task,

        queue

    )



    for item in queue:


        if item["id"] == task["id"]:


            item["status"] = "completed"


            item["updated"] = (

                datetime.now()

                .isoformat()

            )


            item["result_file"] = str(
                output
            )



    save_queue(queue)



    log(
        f"DONE {output}"
    )



if __name__ == "__main__":

    main()

