#!/usr/bin/env python3

import json
import subprocess
from datetime import datetime
from pathlib import Path
import sqlite3


BASE_DIR = Path(__file__).resolve().parent.parent

LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "a18_executive_watchdog.log"

DB_PATH = BASE_DIR / "data" / "mustang_depot.db"

REPORT = BASE_DIR / "reports" / "executive" / "latest.md"


def log(message):

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    stamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with open(
        LOG_FILE,
        "a",
        encoding="utf-8"
    ) as f:
        f.write(
            f"[{stamp}] {message}\n"
        )


def check_database():

    try:

        conn = sqlite3.connect(
            DB_PATH
        )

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


def check_report():

    try:

        if REPORT.exists():

            size = REPORT.stat().st_size

            return {
                "status": "ONLINE",
                "size": size
            }

        return {
            "status": "MISSING"
        }

    except Exception as e:

        return {
            "status": "ERROR",
            "error": str(e)
        }


def check_service():

    try:

        result = subprocess.run(
            [
                "sv",
                "status",
                "a18-executive-scheduler"
            ],
            capture_output=True,
            text=True
        )


        if "run:" in result.stdout:

            return {
                "status": "ONLINE",
                "service": "a18-executive-scheduler"
            }


        return {
            "status": "DOWN",
            "output": result.stdout
        }


    except Exception as e:

        return {
            "status": "ERROR",
            "error": str(e)
        }



def build_health():

    health = {

        "timestamp":
            datetime.now().isoformat(),

        "A18_SYSTEMS":
            "ONLINE",

        "checks": {

            "database":
                check_database(),

            "reports":
                check_report(),

            "scheduler":
                check_service()
        }
    }


    return health



def main():

    print(
        "=== A18 EXECUTIVE WATCHDOG v1.0 ==="
    )


    health = build_health()


    output = json.dumps(
        health,
        indent=2,
        ensure_ascii=False
    )


    print(output)


    log(
        output
    )


    health_file = (
        LOG_DIR /
        "a18_executive_watchdog.json"
    )


    health_file.write_text(
        output,
        encoding="utf-8"
    )


    log(
        "WATCHDOG CHECK COMPLETE"
    )


if __name__ == "__main__":

    main()
