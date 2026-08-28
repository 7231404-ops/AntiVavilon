#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 KANDINSKY CLIENT v3

Real API connector + MOCK fallback
"""

import os
import json
import base64
from pathlib import Path
from datetime import datetime

import requests


BASE_DIR = Path(__file__).parent


IMAGE_DIR = (
    BASE_DIR /
    "storage" /
    "visuals" /
    "images"
)

IMAGE_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def load_env():

    env = BASE_DIR / ".env.dispatcher"

    if not env.exists():
        return

    with open(
        env,
        "r",
        encoding="utf-8"
    ) as f:

        for line in f:

            line = line.strip()

            if (
                not line
                or line.startswith("#")
            ):
                continue

            if "=" in line:

                key, value = line.split(
                    "=",
                    1
                )

                os.environ.setdefault(
                    key,
                    value
                )


load_env()


API_URL = os.getenv(
    "KANDINSKY_API_URL"
)

API_KEY = os.getenv(
    "KANDINSKY_API_KEY"
)



def generate(
    prompt,
    name="visual"
):

    if not API_URL or not API_KEY:

        print(
            "[KANDINSKY] MOCK MODE"
        )

        return {

            "status":
                "mock",

            "image":
                None,

            "created":
                datetime.now()
                .isoformat(),

            "prompt":
                prompt
        }



    print(
        "[KANDINSKY] API MODE"
    )


    try:

        response = requests.post(

            API_URL,

            headers={
                "Authorization":
                    f"Bearer {API_KEY}"
            },

            json={
                "prompt":
                    prompt
            },

            timeout=120
        )


        response.raise_for_status()


        data = response.json()


        image_data = data.get(
            "image"
        )


        if image_data:


            output = (
                IMAGE_DIR /
                f"{name}.png"
            )


            with open(
                output,
                "wb"
            ) as f:

                f.write(
                    base64.b64decode(
                        image_data
                    )
                )


            return {

                "status":
                    "success",

                "image":
                    str(output),

                "created":
                    datetime.now()
                    .isoformat()

            }



        return {

            "status":
                "empty_response",

            "raw":
                data

        }


    except Exception as e:

        return {

            "status":
                "error",

            "error":
                str(e)

        }



if __name__ == "__main__":


    result = generate(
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


    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        )
    )
