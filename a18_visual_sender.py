#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL SENDER

generated JSON
        |
        ↓
Telegram delivery
"""

import json

from pathlib import Path


BASE_DIR = Path(__file__).parent


def load_result(task_id):

    file = (
        BASE_DIR /
        "storage" /
        "visuals" /
        "generated" /
        f"{task_id}.json"
    )

    if not file.exists():
        return None

    with open(
        file,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)



def build_response(task_id):

    result = load_result(task_id)


    if not result:

        return "❌ Visual result not found"



    return f"""
🎨 A18 VISUAL READY

Объект:
{result.get("subject")}

Профиль:
{result.get("profile")}

Статус:
{result.get("status")}

Asset:
{result.get("asset_path")}
"""



if __name__ == "__main__":

    import sys


    if len(sys.argv) < 2:

        print(
            "Usage: python a18_visual_sender.py TASK_ID"
        )

    else:

        print(
            build_response(
                sys.argv[1]
            )
        )

