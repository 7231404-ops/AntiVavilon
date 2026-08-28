#!/usr/bin/env python3

import sys
import subprocess
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "logs" / "telegram_guard.log"

ALLOWED = [
    "telegram_core.py"
]

FORBIDDEN = [
    "a18_sales_bot.py",
    "depo_bot.py",
    "main_bot.py",
    "bot.py"
]


def log(msg):
    LOG.parent.mkdir(exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(
            f"[{datetime.now().isoformat()}] {msg}\n"
        )


def main():

    ps = subprocess.check_output(
        ["ps", "-ef"],
        text=True
    )

    blocked = []

    for line in ps.splitlines():
        for item in FORBIDDEN:
            if item in line and "grep" not in line:
                blocked.append(item)

    if blocked:
        log(f"BLOCKED_POLLERS={blocked}")
        print("BLOCKED:", blocked)
        sys.exit(1)

    log("PASS: Telegram ownership verified")
    print("PASS: Telegram ownership verified")


if __name__ == "__main__":
    main()
