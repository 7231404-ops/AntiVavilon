#!/usr/bin/env python3

import subprocess
import json
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

LOG = BASE_DIR / "logs" / "a18_self_healing.log"


SERVICES = [
    "a18-executive-scheduler",
    "a18-executive-watchdog",
    "a18-incident-guard"
]


def log(text):

    with open(LOG, "a", encoding="utf-8") as f:
        f.write(
            f"[{datetime.now()}] {text}\n"
        )


def check_service(service):

    result = subprocess.run(
        ["sv", "status", service],
        capture_output=True,
        text=True
    )

    return result.returncode == 0 and "run:" in result.stdout


def heal(service):

    if check_service(service):
        log(f"{service}: OK")
        return

    log(f"{service}: FAILED")

    subprocess.run(
        ["sv", "restart", service]
    )

    if check_service(service):
        log(f"{service}: RECOVERED")
    else:
        log(f"{service}: RECOVERY FAILED")


def main():

    print("=== A18 SELF HEALING v1.0 ===")

    for service in SERVICES:
        heal(service)


if __name__ == "__main__":
    main()
