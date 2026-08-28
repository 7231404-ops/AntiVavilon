#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 KANDINSKY CLIENT v1.0

Связь:
A18 Visual Worker -> Kandinsky API

Функции:
- отправка prompt
- получение изображения
- сохранение результата
"""

import os
import base64
import requests
from pathlib import Path


BASE_DIR = Path(__file__).parent


OUTPUT_DIR = (
    BASE_DIR /
    "storage" /
    "visuals" /
    "images"
)

OUTPUT_DIR.mkdir(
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
        f"[KANDINSKY] {text}",
        flush=True
    )



def generate_image(
        prompt,
        task_id
):

    if not CONFIG["api_url"]:

        log(
            "API отсутствует. Создан mock."
        )

        return {
            "status": "mock",
            "image": None,
            "prompt": prompt
        }


    response = requests.post(

        CONFIG["api_url"],

        headers={

            "Authorization":
                f"Bearer {CONFIG['api_key']}"

        },

        json={

            "prompt":
                prompt,

            "width":
                1024,

            "height":
                1024

        },

        timeout=180
    )


    response.raise_for_status()


    data = response.json()


    image_data = (
        data.get("image")
        or
        data.get("data")
    )


    if not image_data:

        return data



    image_bytes = base64.b64decode(
        image_data
    )


    image_file = (
        OUTPUT_DIR /
        f"{task_id}.png"
    )


    with open(
        image_file,
        "wb"
    ) as f:

        f.write(
            image_bytes
        )


    log(
        f"SAVED {image_file}"
    )


    return {

        "status":
            "completed",

        "image":
            str(image_file)

    }



if __name__ == "__main__":


    result = generate_image(

        """
A18.SYSTEMS logistics AI center.
Kazakhstan industrial transport.
Black titanium.
Blue neon.
Realistic enterprise technology.
No text.
""",

        "test-image"

    )


    print(result)
