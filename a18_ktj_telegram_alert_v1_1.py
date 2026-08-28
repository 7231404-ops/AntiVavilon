#!/usr/bin/env python3

"""
A18 KTJ Telegram Executive Alert v1.1

Executive Telegram Alert с защитой от повторной отправки.

Источник:
    A18 OS Executive Command Center

Логика:
    HIGH / CRITICAL -> отправить
    MEDIUM / LOW    -> SKIP
    NORMAL          -> SKIP

Deduplication:
    Один и тот же исполнительный риск
    не отправляется повторно.

ВАЖНО:
- Sovereign DB только READ_ONLY.
- БД не изменяется.
- Telegram-конфигурация берётся из .env.dispatcher.
- Журнал отправок хранится отдельно:
      data/a18_ktj_alert_journal.json
"""

import os
import json
import hashlib
import urllib.request
import urllib.parse
from pathlib import Path

import a18_executive_command_center


ROOT = Path(__file__).resolve().parent

ENV_FILE = ROOT / ".env.dispatcher"

JOURNAL_FILE = (
    ROOT
    / "data"
    / "a18_ktj_alert_journal.json"
)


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
        os.getenv("TELEGRAM_BOT_TOKEN")
        or os.getenv(
            "A18_SYSTEMS_BOT_TOKEN"
        )
        or os.getenv("BOT_TOKEN")
    )

    chat_id = (
        os.getenv("TELEGRAM_CHAT_ID")
        or os.getenv("CHAT_ID")
    )

    return token, chat_id


def load_journal():

    if not JOURNAL_FILE.exists():
        return {
            "alerts": []
        }

    try:

        data = json.loads(
            JOURNAL_FILE.read_text(
                encoding="utf-8"
            )
        )

        if not isinstance(data, dict):
            return {
                "alerts": []
            }

        if not isinstance(
            data.get("alerts"),
            list,
        ):
            data["alerts"] = []

        return data

    except Exception:

        return {
            "alerts": []
        }


def save_journal(data):

    JOURNAL_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary = JOURNAL_FILE.with_suffix(
        ".tmp"
    )

    temporary.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    temporary.replace(
        JOURNAL_FILE
    )


def build_alert_id(report):

    ktj = report[
        "domains"
    ][
        "KTJ"
    ]

    payload = {
        "overall_status":
            report["overall_status"],

        "priority":
            ktj["priority"],

        "action":
            ktj["action"],

        "risk_count":
            ktj["risk_count"],

        "deviation_liters":
            ktj["deviation_liters"],

        "deviation_pct":
            ktj["deviation_pct"],

        "reason":
            (
                report[
                    "top_priority"
                ]["reason"]
                if report[
                    "top_priority"
                ]
                else ""
            ),
    }

    raw = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
    )

    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()[:16]


def is_duplicate(
    journal,
    alert_id,
):

    for item in journal["alerts"]:

        if (
            item.get("alert_id")
            == alert_id
            and item.get("status")
            == "SENT"
        ):
            return True

    return False


def build_message(report):

    ktj = report[
        "domains"
    ][
        "KTJ"
    ]

    reason = (
        report[
            "top_priority"
        ]["reason"]
        if report[
            "top_priority"
        ]
        else "Риски не выявлены."
    )

    return (
        "🚨 A18 OS — EXECUTIVE ALERT\n"
        "\n"
        f"Статус: "
        f"{report['overall_status']}\n"
        f"Приоритет: "
        f"{ktj['priority']}\n"
        f"Действие: "
        f"{ktj['action']}\n"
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
        "Источник: "
        "A18 OS Executive Command Center\n"
        "\n"
        "Alert ID: "
        f"{build_alert_id(report)}"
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

        return json.loads(
            response.read().decode(
                "utf-8"
            )
        )


def main():

    print()
    print("=" * 75)
    print(
        "A18 KTJ TELEGRAM EXECUTIVE ALERT v1.1"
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
            "TELEGRAM CHAT ID NOT FOUND"
        )

        return 1

    report = (
        a18_executive_command_center
        .build_command_center()
    )

    ktj = report[
        "domains"
    ][
        "KTJ"
    ]

    priority = ktj[
        "priority"
    ]

    alert_id = build_alert_id(
        report
    )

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

    print(
        "ALERT ID:",
        alert_id,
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

    journal = load_journal()

    if is_duplicate(
        journal,
        alert_id,
    ):

        print(
            "SEND STATUS: "
            "SKIPPED_DUPLICATE"
        )

        print(
            "REASON: "
            "ALERT ALREADY SENT"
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

        message_id = (
            result[
                "result"
            ][
                "message_id"
            ]
        )

        journal["alerts"].append({

            "alert_id":
                alert_id,

            "status":
                "SENT",

            "telegram_message_id":
                message_id,

            "overall_status":
                report[
                    "overall_status"
                ],

            "priority":
                priority,

            "risk_count":
                ktj[
                    "risk_count"
                ],

            "deviation_liters":
                ktj[
                    "deviation_liters"
                ],

            "deviation_pct":
                ktj[
                    "deviation_pct"
                ],
        })

        save_journal(
            journal
        )

        print(
            "SEND STATUS: SENT"
        )

        print(
            "TELEGRAM MESSAGE ID:",
            message_id,
        )

        print(
            "JOURNAL STATUS: RECORDED"
        )

        print(
            "DEDUP STATUS: ARMED"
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
