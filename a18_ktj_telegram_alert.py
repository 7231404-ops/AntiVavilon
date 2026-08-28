#!/usr/bin/env python3

"""
A18 KTJ Telegram Executive Alert v1.0

Безопасный исполнительный Telegram-алерт.

Источник:
    A18 OS Executive Command Center

Правила:
    HIGH     -> отправить
    CRITICAL -> отправить
    MEDIUM   -> не отправлять
    LOW      -> не отправлять
    NORMAL   -> не отправлять

ВАЖНО:
- БД не изменяет.
- Использует существующий A18 Executive Command Center.
- Токен и Chat ID берутся из .env.
"""

import os
import json
import urllib.request
import urllib.parse
from pathlib import Path

import a18_executive_command_center


ROOT = Path(__file__).resolve().parent
ENV_FILE = ROOT / ".env.dispatcher"


def load_env():

    if not ENV_FILE.exists():
        return

    for line in ENV_FILE.read_text(
        encoding="utf-8"
    ).splitlines():

        line = line.strip()

        if not line:
            continue

        if line.startswith("#"):
            continue

        if "=" not in line:
            continue

        key, value = line.split(
            "=",
            1,
        )

        key = key.strip()
        value = value.strip()

        if key and value:
            os.environ.setdefault(
                key,
                value,
            )


def get_telegram_config():

    load_env()

    token = (
        os.getenv("A18_SYSTEMS_BOT_TOKEN")
        or os.getenv("TELEGRAM_BOT_TOKEN")
    )

    chat_id = os.getenv(
        "TELEGRAM_CHAT_ID"
    )

    return token, chat_id


def build_message(report):

    ktj = report["domains"]["KTJ"]

    reason = (
        report["top_priority"]["reason"]
        if report["top_priority"]
        else "Риски не выявлены."
    )

    return (
        "🚨 A18 OS — EXECUTIVE ALERT\n"
        "\n"
        f"Статус: {report['overall_status']}\n"
        f"Приоритет: {ktj['priority']}\n"
        f"Действие: {ktj['action']}\n"
        "\n"
        "📊 KTJ\n"
        f"Рисковых объектов: "
        f"{ktj['risk_count']}\n"
        f"Общее отклонение: "
        f"{ktj['deviation_liters']:+.1f} л\n"
        f"Общее отклонение: "
        f"{ktj['deviation_pct']:+.1f}%\n"
        "\n"
        "🔎 Причина:\n"
        f"{reason}\n"
        "\n"
        "➡️ Следующее действие:\n"
        f"{report['next_action']}\n"
        "\n"
        "Режим: READ_ONLY\n"
        "Источник: A18 OS Executive Command Center"
    )


def send_telegram(
    token,
    chat_id,
    message,
):

    url = (
        "https://api.telegram.org/"
        f"bot{token}/sendMessage"
    )

    payload = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": message,
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        method="POST",
    )

    with urllib.request.urlopen(
        request,
        timeout=15,
    ) as response:

        data = json.loads(
            response.read().decode(
                "utf-8"
            )
        )

    return data


def main():

    print()
    print("=" * 75)
    print(
        "A18 KTJ TELEGRAM EXECUTIVE ALERT v1.0"
    )
    print("=" * 75)

    token, chat_id = (
        get_telegram_config()
    )

    if not token:
        print(
            "CONFIG STATUS: ERROR"
        )
        print(
            "TELEGRAM TOKEN NOT FOUND"
        )
        return 1

    if not chat_id:
        print(
            "CONFIG STATUS: ERROR"
        )
        print(
            "TELEGRAM_CHAT_ID NOT FOUND"
        )
        return 1

    report = (
        a18_executive_command_center
        .build_command_center()
    )

    priority = report[
        "domains"
    ][
        "KTJ"
    ][
        "priority"
    ]

    print(
        "EXECUTIVE STATUS:",
        report[
            "overall_status"
        ],
    )

    print(
        "PRIORITY:",
        priority,
    )

    if priority not in (
        "HIGH",
        "CRITICAL",
    ):

        print(
            "SEND STATUS: SKIPPED"
        )

        print(
            "REASON: "
            "NO HIGH/CRITICAL RISK"
        )

        return 0

    message = build_message(
        report
    )

    print(
        "SEND STATUS: SENDING"
    )

    result = send_telegram(
        token,
        chat_id,
        message,
    )

    if result.get("ok"):

        print(
            "SEND STATUS: SENT"
        )

        print(
            "TELEGRAM MESSAGE ID:",
            result[
                "result"
            ][
                "message_id"
            ],
        )

        return 0

    print(
        "SEND STATUS: ERROR"
    )

    print(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2,
        )
    )

    return 1


if __name__ == "__main__":
    raise SystemExit(
        main()
    )
