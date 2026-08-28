#!/data/data/com.termux/files/usr/bin/python3
# -*- coding: utf-8 -*-

"""
A18 VISUAL DISPATCHER v1.0

Telegram → Visual Engine → Registry → Queue
"""

import uuid
from pathlib import Path

from a18_visual_engine_v12 import generate_visual


PROFILES = {
    "logistics": "logistics",
    "логистика": "logistics",

    "oil": "oil_gas",
    "нефть": "oil_gas",

    "industrial": "industrial",
    "производство": "industrial",

    "security": "security",
    "безопасность": "security",

    "dashboard": "dashboard",
}


def detect_profile(text):

    lower = text.lower()

    for key, value in PROFILES.items():

        if key in lower:
            return value

    return "industrial"



def create_visual_request(text):

    profile = detect_profile(text)

    subject = text

    result = generate_visual(
        subject,
        profile
    )

    return {

        "status": "queued",

        "visual_id":
            result["job"]["id"],

        "profile":
            profile,

        "subject":
            subject,

        "file":
            result["file"]

    }



def telegram_visual_response(text):

    result = create_visual_request(text)

    return f"""
🎨 A18 VISUAL TASK CREATED

Объект:
{result['subject']}

Профиль:
{result['profile'].upper()}

ID:
{result['visual_id']}

Статус:
🟡 QUEUED

Файл:
{result['file']}

Worker ожидает обработки.
"""



if __name__ == "__main__":

    print(
        telegram_visual_response(
            "ТОО Костанай-Транс логистика"
        )
    )
