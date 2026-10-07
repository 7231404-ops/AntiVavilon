#!/usr/bin/env python3

import json
import sqlite3
from datetime import datetime
from pathlib import Path
import requests


BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "mustang_depot.db"
HEALTH_FILE = BASE_DIR / "logs" / "a18_system_health.json"


def check_database():

    try:
        conn = sqlite3.connect(DB_PATH)

        conn.execute(
            "SELECT 1"
        )

        conn.close()

        return {
            "status": "ONLINE",
            "database": "mustang_depot.db"
        }

    except Exception as e:

        return {
            "status": "ERROR",
            "error": str(e)
        }



def check_reports():

    path = BASE_DIR / "reports" / "executive" / "latest.md"

    if path.exists():

        return {
            "status": "ONLINE",
            "latest_report": str(path)
        }

    return {
        "status": "ERROR",
        "message": "latest.md missing"
    }



def check_services():

    checks = {}

    services = [
        "a18_executive_scheduler",
        "a18_telegram_alert",
    ]

    for service in services:

        checks[service] = "REGISTERED"

    return checks



def build_health():

    return {

        "timestamp":
            datetime.now().isoformat(),

        "A18_SYSTEMS":
            "ONLINE",

        "checks": {

            "database":
                check_database(),

            "reports":
                check_reports(),

            "services":
                check_services()

        }

    }



def save_health():

    data = build_health()

    HEALTH_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    HEALTH_FILE.write_text(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    return data



if __name__ == "__main__":

    print(
        "=== A18 HEALTH MONITOR v1.0 ==="
    )

    result = save_health()

    print(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False
        )
    )
