#!/usr/bin/env python3

import os
import sys
import requests
from pathlib import Path
from datetime import datetime, timezone

BASE = Path.home() / "AntiVavilon"
STATE_FILE = BASE / "modules/radio102/watchdog/state.env"
ENV_FILE = BASE / ".env"

def load_env():
    if not ENV_FILE.exists():
        return {}

    data = {}

    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")

    return data


def load_state():
    if not STATE_FILE.exists():
        return {}

    data = {}

    for line in STATE_FILE.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            data[key] = value

    return data


def save_state(state):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)

    content = "\n".join(
        f"{key}={value}"
        for key, value in state.items()
    )

    STATE_FILE.write_text(content + "\n", encoding="utf-8")


def send_telegram(text):
    env = load_env()

    token = env.get("TELEGRAM_BOT_TOKEN", "")
    chat_id = env.get("TELEGRAM_CHAT_ID", "")

    if not token or not chat_id:
        print("TELEGRAM_NOT_CONFIGURED")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    payload = {
        "chat_id": chat_id,
        "text": text,
    }

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=10,
        )

        if response.ok:
            print("TELEGRAM_SENT")
            return True

        print(
            f"TELEGRAM_FAILED "
            f"HTTP={response.status_code}"
        )

    except Exception as exc:
        print(f"TELEGRAM_ERROR={exc}")

    return False


def now():
    return datetime.now(
        timezone.utc
    ).astimezone().strftime(
        "%Y-%m-%d %H:%M:%S"
    )


def main():
    if len(sys.argv) < 2:
        print(
            "Usage: radio102_alerts.py "
            "<HEALTHY|DEGRADED|DOWN|RECOVERED> [details]"
        )
        sys.exit(1)

    status = sys.argv[1]
    details = " ".join(sys.argv[2:]).strip()

    state = load_state()
    previous = state.get("STATUS", "UNKNOWN")

    if status == "HEALTHY":
        message = (
            "🟢 RADIO102 HEALTHY\n\n"
            "Все системы работают штатно.\n"
            f"Время: {now()}"
        )

    elif status == "DEGRADED":
        message = (
            "🟡 RADIO102 DEGRADED\n\n"
            "Обнаружено частичное нарушение работы.\n"
            f"Причина: {details}\n"
            f"Время: {now()}"
        )

    elif status == "DOWN":
        message = (
            "🔴 RADIO102 ALERT\n\n"
            "Обнаружена авария вещания.\n"
            f"Причина: {details}\n"
            f"Время: {now()}"
        )

    elif status == "RECOVERED":
        message = (
            "🟢 RADIO102 RECOVERED\n\n"
            "Вещание восстановлено.\n"
            f"Время: {now()}"
        )

    else:
        print(f"UNKNOWN_STATUS={status}")
        sys.exit(1)

    # Не отправляем повторное одинаковое состояние
    if status == previous:
        print(
            f"NO_ALERT: state unchanged "
            f"({status})"
        )
        return

    if send_telegram(message):
        state["STATUS"] = status
        state["LAST_ALERT"] = now()
        save_state(state)

        print(
            f"STATE_CHANGED: "
            f"{previous} -> {status}"
        )


if __name__ == "__main__":
    main()
