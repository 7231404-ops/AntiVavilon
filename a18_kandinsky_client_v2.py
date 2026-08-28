#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 KANDINSKY CLIENT v2

Real API + MOCK fallback
"""

import os
import json
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).parent


def load_env_file():

    env_file = BASE_DIR / ".env.dispatcher"

    if not env_file.exists():
        return

    with open(
        env_file,
        "r",
        encoding="utf-8"
    ) as f:

        for line in f:

            line = line.strip()

            if not line:
                continue

            if line.startswith("#"):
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


load_env_file()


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
            "[KANDINSKY] API отсутствует. MOCK MODE"
        )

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



    print(
        "[KANDINSKY] API MODE"
    )


    # здесь будет настоящий POST


    return {

        "status":
            "api-ready",

        "prompt":
            prompt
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
"""
    )


    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        )
    )
