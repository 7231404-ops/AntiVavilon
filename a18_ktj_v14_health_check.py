#!/usr/bin/env python3

"""
A18 KTJ V1.4 Health Check

Development layer.
Read-only diagnostics for KTJ Executive Alert.
"""

import json
from pathlib import Path
from datetime import datetime


ROOT = Path(__file__).resolve().parent


def check_files():

    required = [
        "a18_ktj_telegram_alert_v1_3.py",
        "run_a18_ktj_alert_v1_2_1.sh",
        "data/a18_ktj_alert_journal.json",
    ]

    result = {}

    for item in required:
        result[item] = (ROOT / item).exists()

    return result


def load_journal():

    p = ROOT / "data/a18_ktj_alert_journal.json"

    if not p.exists():
        return {}

    return json.loads(
        p.read_text(
            encoding="utf-8"
        )
    )


def build_health_report():

    journal = load_journal()

    return {
        "module": "A18 KTJ V1.4 Health Check",
        "time": datetime.now().isoformat(),
        "mode": "READ_ONLY",
        "files": check_files(),
        "journal_records":
            len(
                journal.get(
                    "alerts",
                    []
                )
            ),
        "status": "READY"
    }


if __name__ == "__main__":

    print(
        json.dumps(
            build_health_report(),
            ensure_ascii=False,
            indent=2
        )
    )
