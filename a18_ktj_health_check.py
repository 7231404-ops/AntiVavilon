#!/usr/bin/env python3

"""
A18 KTJ HEALTH CHECK v1.0

READ_ONLY diagnostic.

Проверяет:
- Cron
- Runner v1.2.1
- Python compile
- Executive Command Center
- KTJ status
- Dedup Journal
- Lock
- Alert log
- Last Telegram alert
"""

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent

RUNNER = ROOT / "run_a18_ktj_alert_v1_2_1.sh"

PYTHON_ENGINE = (
    ROOT / "a18_ktj_telegram_alert_v1_1.py"
)

JOURNAL = (
    ROOT
    / "data"
    / "a18_ktj_alert_journal.json"
)

LOCK = (
    ROOT
    / "runtime"
    / "a18_ktj_alert_v1_2_1.lock"
)

LOG = (
    ROOT
    / "logs"
    / "a18_ktj_alert_v1_2_1.log"
)


def status(ok):
    return "OK" if ok else "ERROR"


def check_cron():

    try:

        result = subprocess.run(
            ["crontab", "-l"],
            capture_output=True,
            text=True,
            timeout=5,
        )

        cron = result.stdout

        expected = (
            "0 8 * * * cd "
            "/data/data/com.termux/files/home/"
            "AntiVavilon && "
            "./run_a18_ktj_alert_v1_2_1.sh"
        )

        return expected in cron

    except Exception:

        return False


def check_python():

    try:

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "py_compile",
                str(PYTHON_ENGINE),
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )

        return result.returncode == 0

    except Exception:

        return False


def load_journal():

    if not JOURNAL.exists():

        return {
            "alerts": []
        }

    try:

        data = json.loads(
            JOURNAL.read_text(
                encoding="utf-8"
            )
        )

        if not isinstance(
            data,
            dict,
        ):

            return {
                "alerts": []
            }

        return data

    except Exception:

        return {
            "alerts": []
        }


def check_executive():

    try:

        import a18_executive_command_center

        report = (
            a18_executive_command_center
            .build_command_center()
        )

        return report

    except Exception as exc:

        return {
            "error": str(exc)
        }


def main():

    print()
    print("=" * 75)
    print(
        "A18 KTJ HEALTH CHECK v1.0"
    )
    print("=" * 75)

    # --------------------------------------------------
    # CRON
    # --------------------------------------------------

    cron_ok = check_cron()

    print()
    print(
        "CRON              :",
        status(cron_ok),
    )

    print(
        "SCHEDULE           : 08:00 DAILY"
    )

    # --------------------------------------------------
    # RUNNER
    # --------------------------------------------------

    runner_ok = (
        RUNNER.exists()
        and RUNNER.is_file()
        and RUNNER.stat().st_mode & 0o111
    )

    print(
        "RUNNER             :",
        status(runner_ok),
    )

    print(
        "RUNNER VERSION     : v1.2.1"
    )

    # --------------------------------------------------
    # PYTHON
    # --------------------------------------------------

    python_ok = (
        PYTHON_ENGINE.exists()
        and check_python()
    )

    print(
        "PYTHON ENGINE       :",
        status(python_ok),
    )

    # --------------------------------------------------
    # EXECUTIVE CORE
    # --------------------------------------------------

    report = check_executive()

    executive_ok = (
        isinstance(
            report,
            dict,
        )
        and "domains" in report
        and "KTJ" in report[
            "domains"
        ]
    )

    print(
        "EXECUTIVE CORE      :",
        status(executive_ok),
    )

    # --------------------------------------------------
    # KTJ
    # --------------------------------------------------

    if executive_ok:

        ktj = report[
            "domains"
        ][
            "KTJ"
        ]

        print(
            "KTJ STATUS          :",
            report[
                "overall_status"
            ],
        )

        print(
            "KTJ PRIORITY        :",
            ktj[
                "priority"
            ],
        )

        print(
            "KTJ RISK COUNT      :",
            ktj[
                "risk_count"
            ],
        )

        print(
            "KTJ DEVIATION L     :",
            ktj[
                "deviation_liters"
            ],
        )

        print(
            "KTJ DEVIATION %     :",
            ktj[
                "deviation_pct"
            ],
        )

    else:

        print(
            "KTJ STATUS          : ERROR"
        )

    # --------------------------------------------------
    # JOURNAL
    # --------------------------------------------------

    journal = load_journal()

    journal_ok = (
        JOURNAL.exists()
        and isinstance(
            journal.get(
                "alerts"
            ),
            list,
        )
    )

    print()
    print(
        "DEDUP JOURNAL       :",
        status(journal_ok),
    )

    alerts = journal.get(
        "alerts",
        [],
    )

    print(
        "JOURNAL ENTRIES     :",
        len(alerts),
    )

    # --------------------------------------------------
    # LAST ALERT
    # --------------------------------------------------

    if alerts:

        last = alerts[-1]

        print()
        print(
            "LAST ALERT ID       :",
            last.get(
                "alert_id",
                "N/A",
            ),
        )

        print(
            "LAST ALERT STATUS   :",
            last.get(
                "status",
                "N/A",
            ),
        )

        print(
            "TELEGRAM MESSAGE ID :",
            last.get(
                "telegram_message_id",
                "N/A",
            ),
        )

        print(
            "LAST ALERT PRIORITY :",
            last.get(
                "priority",
                "N/A",
            ),
        )

    else:

        print()
        print(
            "LAST ALERT          : NONE"
        )

    # --------------------------------------------------
    # LOCK
    # --------------------------------------------------

    lock_clean = not LOCK.exists()

    print()
    print(
        "LOCK STATUS         :",
        "CLEAN"
        if lock_clean
        else "ACTIVE",
    )

    # --------------------------------------------------
    # LOG
    # --------------------------------------------------

    log_ok = (
        LOG.exists()
        and LOG.is_file()
        and LOG.stat().st_size > 0
    )

    print(
        "ALERT LOG           :",
        status(log_ok),
    )

    if log_ok:

        try:

            lines = (
                LOG.read_text(
                    encoding="utf-8",
                    errors="replace",
                )
                .splitlines()
            )

            print(
                "LOG LINES           :",
                len(lines),
            )

            recent = [
                line
                for line in lines
                if (
                    "RUN STATUS:"
                    in line
                    or
                    "SEND STATUS:"
                    in line
                )
            ]

            if recent:

                print()
                print(
                    "LAST LOG STATUS     :",
                    recent[-1],
                )

        except Exception:

            pass

    # --------------------------------------------------
    # OVERALL
    # --------------------------------------------------

    overall_ok = all(
        [
            cron_ok,
            runner_ok,
            python_ok,
            executive_ok,
            journal_ok,
            lock_clean,
            log_ok,
        ]
    )

    print()
    print("=" * 75)

    print(
        "A18 KTJ HEALTH      :",
        "HEALTHY"
        if overall_ok
        else "ATTENTION REQUIRED",
    )

    print("=" * 75)

    return 0 if overall_ok else 1


if __name__ == "__main__":

    raise SystemExit(
        main()
    )
