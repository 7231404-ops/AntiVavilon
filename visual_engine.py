#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL ENGINE v1.0

Генератор визуальных материалов:
- Telegram карточки
- презентации
- схемы
- обложки
- маркетинговые изображения

Backend:
- Kandinsky API
- локальный AI backend
- fallback placeholder
"""

import os
import json
import time
import uuid
import requests
from pathlib import Path


BASE_DIR = Path(__file__).parent

OUTPUT_DIR = BASE_DIR / "storage" / "visuals"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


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


def log(msg):
    print(
        f"[VISUAL_ENGINE] {msg}",
        flush=True
    )


def create_job(prompt, style="a18"):

    job = {
        "id": str(uuid.uuid4()),
        "created": time.time(),
        "prompt": prompt,
        "style": style
    }

    return job



def kandinsky_generate(job):

    """
    Подключение к Kandinsky API.

    Если API не задан:
    создаём безопасный ответ-заглушку.
    """

    if not CONFIG["api_url"]:
        log(
            "Kandinsky API не настроен. "
            "Создана очередь задачи."
        )

        return {
            "status": "queued",
            "job": job
        }


    headers = {
        "Authorization":
            f"Bearer {CONFIG['api_key']}"
    }


    payload = {
        "prompt": job["prompt"],
        "style": job["style"],
        "width": 1024,
        "height": 1024
    }


    r = requests.post(
        CONFIG["api_url"],
        headers=headers,
        json=payload,
        timeout=120
    )


    r.raise_for_status()

    return r.json()



def save_metadata(job, result):

    path = OUTPUT_DIR / (
        job["id"] + ".json"
    )

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            {
                "job": job,
                "result": result
            },
            f,
            ensure_ascii=False,
            indent=2
        )

    return path



def generate_visual(
        prompt,
        style="a18"
):

    log(
        f"NEW TASK: {prompt}"
    )

    job = create_job(
        prompt,
        style
    )


    result = kandinsky_generate(
        job
    )


    meta = save_metadata(
        job,
        result
    )


    log(
        f"DONE {meta}"
    )


    return {
        "job": job,
        "result": result,
        "metadata": str(meta)
    }



if __name__ == "__main__":


    test = generate_visual(
        """
        A18.SYSTEMS futuristic industrial AI dashboard,
        Kazakhstan logistics,
        black titanium style,
        blue neon,
        premium enterprise technology,
        no text
        """,
        style="cyber-industrial"
    )


    print(
        json.dumps(
            test,
            ensure_ascii=False,
            indent=2
        )
    )
