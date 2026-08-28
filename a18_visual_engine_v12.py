#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL ENGINE v12

A18.SYSTEMS Visual Intelligence Layer

Функции:
- создание визуальных задач
- фирменные профили
- очередь Kandinsky
- регистрация активов
- хранение истории
"""

import os
import json
import time
import uuid
from pathlib import Path
import requests

from a18_visual_profiles import get_profile
from visual_registry import register_visual
from a18_visual_queue import add_task
from a18_visual_queue import add_task


BASE_DIR = Path(__file__).parent


VISUAL_DIR = (
    BASE_DIR /
    "storage" /
    "visuals" /
    "v12"
)

VISUAL_DIR.mkdir(
    parents=True,
    exist_ok=True
)


CONFIG = {

    "api_url":
        os.getenv(
            "KANDINSKY_API_URL",
            ""
        ),

    "api_key":
        os.getenv(
            "KANDINSKY_API_KEY",
            ""
        )
}



def log(text):

    print(
        f"[A18-VISUAL] {text}",
        flush=True
    )



def build_prompt(
        subject,
        profile
):

    return f"""
A18.SYSTEMS premium enterprise visualization.

Black titanium materials.
Blue neon interface.
Industrial AI technology.
Kazakhstan infrastructure.
Corporate B2B style.
Ultra realistic.
No text.
No watermark.
No cartoon.

DOMAIN:

{get_profile(profile)}

MAIN SUBJECT:

{subject}

STYLE:

Cyber industrial.
Enterprise technology.
Future factory.
AI command center.
"""



def create_job(
        subject,
        profile
):

    return {

        "id":
            str(uuid.uuid4()),

        "created":
            time.time(),

        "subject":
            subject,

        "profile":
            profile,

        "prompt":
            build_prompt(
                subject,
                profile
            )
    }



def send_kandinsky(job):

    if not CONFIG["api_url"]:

        return {

            "status":
                "queued",

            "reason":
                "Kandinsky API not configured",

            "prompt":
                job["prompt"]
        }



    response = requests.post(

        CONFIG["api_url"],

        headers={
            "Authorization":
                f"Bearer {CONFIG['api_key']}"
        },

        json={

            "prompt":
                job["prompt"],

            "width":
                1024,

            "height":
                1024
        },

        timeout=120
    )


    response.raise_for_status()

    return response.json()



def save_job(
        job,
        result
):

    path = (
        VISUAL_DIR /
        f"{job['id']}.json"
    )


    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(

            {
                "job":
                    job,

                "result":
                    result

            },

            f,

            ensure_ascii=False,

            indent=2
        )


    return path



def generate_visual(
        subject,
        profile="industrial"
):

    log(
        f"CREATE {subject}"
    )


    job = create_job(
        subject,
        profile
    )


    result = send_kandinsky(
        job
    )


    file = save_job(
        job,
        result
    )


    registry = register_visual(

        client=subject,

        profile=profile,

        prompt=job["prompt"],

        status=result.get(
            "status",
            "queued"
        ),

        source_file=str(file)

    )


    add_task(
        visual_id=job["id"],
        subject=subject,
        profile=profile
    )


    add_task(
        visual_id=job["id"],
        subject=subject,
        profile=profile
    )


    log(
        f"SAVED {file}"
    )


    return {

        "job":
            job,

        "result":
            result,

        "registry":
            registry,

        "file":
            str(file)
    }




if __name__ == "__main__":


    result = generate_visual(

        "ТОО Костанай-Транс. Логистический центр.",

        "logistics"

    )


    print(

        json.dumps(

            result,

            ensure_ascii=False,

            indent=2

        )

    )
