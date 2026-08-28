#!/usr/bin/env python3

"""
A18 KTJ Telegram Executive Alert v1.3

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
import os
import tempfile
from contextlib import contextmanager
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

# ============================================================
# A18 KTJ PRODUCTION SAFETY CONTROLS
# ============================================================

TEST_JOURNAL_FILE = (
    ROOT
    / "data"
    / "a18_ktj_test_alert_journal.json"
)

LOCK_FILE = (
    ROOT
    / "data"
    / ".a18_ktj_production_send.lock"
)

PRODUCTION_SEND_ENV = (
    "A18_KTJ_PRODUCTION_SEND"
)

TEST_MODE_ENV = (
    "A18_KTJ_TEST_MODE"
)


def production_send_enabled():
    return (
        os.getenv(
            PRODUCTION_SEND_ENV,
            ""
        ).strip().lower()
        in (
            "1",
            "true",
            "yes",
            "on",
        )
    )


def test_mode_enabled():
    return (
        os.getenv(
            TEST_MODE_ENV,
            ""
        ).strip().lower()
        in (
            "1",
            "true",
            "yes",
            "on",
        )
    )


def get_active_journal_file():
    if test_mode_enabled():
        return TEST_JOURNAL_FILE

    return JOURNAL_FILE


@contextmanager
def production_send_lock():

    LOCK_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    fd = None

    try:

        fd = os.open(
            str(LOCK_FILE),
            os.O_CREAT
            | os.O_EXCL
            | os.O_WRONLY,
        )

        os.write(
            fd,
            str(os.getpid()).encode(
                "utf-8"
            ),
        )

        yield

    except FileExistsError:

        raise RuntimeError(
            "PRODUCTION_SEND_LOCK_ACTIVE"
        )

    finally:

        if fd is not None:

            try:
                os.close(fd)
            except Exception:
                pass

            try:
                LOCK_FILE.unlink(
                    missing_ok=True
                )
            except Exception:
                pass


def require_production_send_guard():

    if test_mode_enabled():

        raise RuntimeError(
            "PRODUCTION_SEND_BLOCKED: "
            "TEST_MODE_ACTIVE"
        )

    if not production_send_enabled():

        raise RuntimeError(
            "PRODUCTION_SEND_BLOCKED: "
            f"{PRODUCTION_SEND_ENV}=1 REQUIRED"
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

    journal_file = (
        get_active_journal_file()
    )

    if not journal_file.exists():
        return {
            "alerts": []
        }

    try:

        data = json.loads(
            journal_file.read_text(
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

    journal_file = (
        get_active_journal_file()
    )

    journal_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    payload = json.dumps(
        data,
        ensure_ascii=False,
        indent=2,
    )

    fd, temporary_name = tempfile.mkstemp(
        prefix=".a18_ktj_journal_",
        suffix=".tmp",
        dir=str(journal_file.parent),
        text=True,
    )

    temporary = Path(
        temporary_name
    )

    try:

        with os.fdopen(
            fd,
            "w",
            encoding="utf-8",
        ) as handle:

            handle.write(
                payload
            )

            handle.flush()

            os.fsync(
                handle.fileno()
            )

        temporary.replace(
            journal_file
        )

    except Exception:

        try:
            temporary.unlink(
                missing_ok=True
            )
        except Exception:
            pass

        raise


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

    alerts = journal.get(
        "alerts",
        []
    )

    for item in alerts:

        if not isinstance(
            item,
            dict,
        ):
            continue

        existing_alert_id = str(
            item.get(
                "alert_id",
                ""
            )
            or ""
        ).strip()

        existing_status = str(
            item.get(
                "status",
                ""
            )
            or ""
        ).upper().strip()

        if (
            existing_alert_id
            and existing_alert_id
            == str(alert_id).strip()
            and existing_status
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

    risks = report.get(
        "risks",
        [],
    )

    risk_lines = []

    for index, risk in enumerate(
        risks,
        start=1,
    ):
        risk_lines.append(
            f"{index}. "
            f"{risk.get('type', 'UNKNOWN')} "
            f"{risk.get('name', 'UNKNOWN')} | "
            f"{risk.get('deviation_liters', 0.0):+.1f} л | "
            f"{risk.get('deviation_pct', 0.0):+.1f}% | "
            f"{risk.get('priority', 'UNKNOWN')} | "
            f"{risk.get('action', 'UNKNOWN')}"
        )

    risk_details = (
        "\n".join(risk_lines)
        if risk_lines
        else "Конкретные рисковые объекты не выявлены."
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
        "🚂 Рисковые объекты:\n"
        f"{risk_details}\n"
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



def has_telegram_message_id(
    journal,
    telegram_message_id,
):
    """
    Return True if telegram_message_id already exists
    in any journal alert record.

    Historical records are never modified.
    This guard only prevents a new duplicate record
    from being written.
    """

    if telegram_message_id is None:
        return False

    target = str(
        telegram_message_id
    ).strip()

    if not target:
        return False

    for item in journal.get(
        "alerts",
        []
    ):

        if not isinstance(
            item,
            dict
        ):
            continue

        existing = item.get(
            "telegram_message_id"
        )

        if existing is None:
            continue

        if str(
            existing
        ).strip() == target:

            return True

    return False



def main():

    print()
    print("=" * 75)
    print(
        "A18 KTJ TELEGRAM EXECUTIVE ALERT v1.3"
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

    if not test_mode_enabled():

        require_production_send_guard()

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

        if has_telegram_message_id(
            journal,
            message_id,
        ):

            print(
                "JOURNAL STATUS: BLOCKED"
            )

            print(
                "MESSAGE ID GUARD: DUPLICATE"
            )

            print(
                "TELEGRAM MESSAGE ID:",
                message_id,
            )

            print(
                "REASON:",
                "telegram_message_id already exists "
                "in journal",
            )

            return 1


        journal["alerts"].append({

            "alert_id":
                alert_id,

            "send_mode":
                (
                    "TEST"
                    if test_mode_enabled()
                    else "PRODUCTION"
                ),

            "test_run_id":
                (
                    os.getenv(
                        "A18_KTJ_TEST_RUN_ID",
                        ""
                    ).strip()
                    if test_mode_enabled()
                    else None
                ),

            "alert_created_at":
                __import__(
                    "datetime"
                ).datetime.utcnow().isoformat()
                + "Z",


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
