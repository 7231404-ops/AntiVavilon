#!/usr/bin/env python3

import os
import requests
from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(
    BASE_DIR / ".env.dispatcher"
)


BOT_TOKEN = os.getenv(
    "TELEGRAM_BOT_TOKEN"
)

CHAT_ID = os.getenv(
    "TELEGRAM_CHAT_ID"
)


def send_alert(message):

    if not BOT_TOKEN or not CHAT_ID:
        raise RuntimeError(
            "Telegram config missing"
        )

    url = (
        f"https://api.telegram.org/"
        f"bot{BOT_TOKEN}/sendMessage"
    )

    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }

    r = requests.post(
        url,
        json=payload,
        timeout=30
    )

    return r.json()


if __name__ == "__main__":

    print("=== A18 TELEGRAM TEST ===")

    result = send_alert(
        """A18.SYSTEMS

Executive Intelligence

STATUS:
READY

Report pipeline:
ONLINE"""
    )

    print(result)
