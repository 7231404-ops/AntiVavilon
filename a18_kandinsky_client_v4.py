#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 KANDINSKY CLIENT v4

Real API + MOCK fallback
"""

import os
import json
import base64
import requests

from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).parent


def load_env():

    env = BASE_DIR / ".env.dispatcher"

    if not env.exists():
        return

    for line in env.read_text(
        encoding="utf-8"
    ).splitlines():

        line=line.strip()

        if (
            not line
            or line.startswith("#")
            or "=" not in line
        ):
            continue

        k,v=line.split("=",1)

        os.environ.setdefault(
            k.strip(),
            v.strip()
        )


load_env()


API_URL = os.getenv(
    "KANDINSKY_API_URL"
)

API_KEY = os.getenv(
    "KANDINSKY_API_KEY"
)


def mock(prompt):

    return {

        "status":
            "mock",

        "image":
            None,

        "created":
            datetime.now().isoformat(),

        "prompt":
            prompt
    }



def generate(
    prompt,
    name="visual"
):

    if not API_URL or not API_KEY:

        print(
            "[KANDINSKY] MOCK MODE"
        )

        return mock(prompt)


    print(
        "[KANDINSKY] API MODE"
    )


    try:

        response = requests.post(

            API_URL,

            headers={
                "Authorization":
                    f"Bearer {API_KEY}",

                "Content-Type":
                    "application/json"
            },

            json={

                "prompt":
                    prompt,

                "name":
                    name

            },

            timeout=120

        )


        response.raise_for_status()


        data=response.json()


        return {

            "status":
                "success",

            "image":
                data.get(
                    "image"
                ),

            "created":
                datetime.now().isoformat(),

            "raw":
                data

        }


    except Exception as e:


        print(
            "[KANDINSKY] ERROR:",
            e
        )


        return mock(prompt)



if __name__ == "__main__":


    result=generate(
"""
A18.SYSTEMS logistics AI center.
Kazakhstan industrial transport.
Black titanium.
Blue neon.
Realistic enterprise technology.
No text.
"""
    )


    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        )
    )
