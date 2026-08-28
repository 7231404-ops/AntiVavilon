#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL ENGINE v1.1

Enterprise visual intelligence layer.

Features:
- A18 brand prompt builder
- visual profiles
- Kandinsky backend ready
- metadata queue
- Telegram-ready output
"""

import os
import json
import time
import uuid
from pathlib import Path

import requests

from a18_visual_profiles import get_profile


BASE_DIR = Path(__file__).parent

OUTPUT_DIR = (
    BASE_DIR /
    "storage" /
    "visuals" /
    "v11"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


CONFIG = {
    "provider": os.getenv(
        "VISUAL_PROVIDER",
        "kandinsky"
    ),

    "api_url": os.getenv(
        "KANDINSKY_API_URL",
        ""
    ),

    "api_key": os.getenv(
        "KANDINSKY_API_KEY",
        ""
    )
}


A18_BRAND_RULES = """
A18.SYSTEMS premium enterprise visualization.
Black titanium materials.
Blue neon interface elements.
Industrial AI technology.
Kazakhstan infrastructure.
High quality corporate design.
Realistic.
No text.
No watermark.
No cartoon.
"""


def log(message):

    print(
        f"[A18-VISUAL] {message}",
        flush=True
    )


def build_prompt(
    subject,
    profile="industrial"
):

    return f"""
{A18_BRAND_RULES}

Domain profile:
{get_profile(profile)}

Main object:
{subject}

Style:
cyber industrial,
enterprise technology,
future factory,
AI control system.
"""


def create_job(
    subject,
    profile
):

    return {

        "id": str(uuid.uuid4()),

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


def kandinsky_request(job):

    if not CONFIG["api_url"]:

        return {

            "status":
                "queued",

            "reason":
                "Kandinsky API not configured",

            "prompt":
                job["prompt"]
        }


    headers = {

        "Authorization":
            f"Bearer {CONFIG['api_key']}"
    }


    payload = {

        "prompt":
            job["prompt"],

        "width":
            1024,

        "height":
            1024
    }


    response = requests.post(
        CONFIG["api_url"],
        headers=headers,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    return response.json()


def save_job(
    job,
    result
):

    path = (
        OUTPUT_DIR /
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

    result = kandinsky_request(
        job
    )

    file = save_job(
        job,
        result
    )

    log(
        f"SAVED {file}"
    )

    return {

        "job":
            job,

        "result":
            result,

        "file":
            str(file)
    }



if __name__ == "__main__":


    test = generate_visual(

        subject=
        "ТОО Костанай-Транс. "
        "Логистический центр.",

        profile=
        "logistics"
    )


    print(
        json.dumps(
            test,
            ensure_ascii=False,
            indent=2
        )
    )
