#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

import os
import base64
import requests
from pathlib import Path


BASE_DIR = Path(__file__).parent


def load_env():

    env = BASE_DIR / ".env.dispatcher"

    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line:
                k,v=line.split("=",1)
                os.environ.setdefault(k,v)


load_env()


API_URL = os.getenv("KANDINSKY_API_URL")
API_KEY = os.getenv("KANDINSKY_API_KEY")



def generate_image(prompt, output):

    output = Path(output)

    if not API_URL or not API_KEY:

        print("[IMAGE] MOCK")

        output.write_text(
            prompt,
            encoding="utf-8"
        )

        return {
            "status":"mock",
            "file":str(output)
        }


    print("[IMAGE] REAL API")


    r = requests.post(
        API_URL,
        headers={
            "Authorization":API_KEY
        },
        json={
            "prompt":prompt
        },
        timeout=120
    )


    data=r.json()


    if "image" in data:

        img=base64.b64decode(
            data["image"]
        )

        output.write_bytes(img)


    return {
        "status":"generated",
        "file":str(output)
    }
