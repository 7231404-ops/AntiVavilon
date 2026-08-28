import json
import os
from pathlib import Path
from datetime import datetime


REGISTRY = Path("config/telegram_registry.json")
LOG_FILE = Path("logs/telegram_ownership.log")


def check_ownership(entrypoint="telegram_core.py"):
    if not REGISTRY.exists():
        raise RuntimeError("Telegram registry missing")

    with REGISTRY.open("r", encoding="utf-8") as f:
        data = json.load(f)

    canonical = data.get("canonical_entrypoint")

    if canonical != entrypoint:
        raise RuntimeError(
            f"TELEGRAM OWNERSHIP VIOLATION: "
            f"{entrypoint} != {canonical}"
        )

    return True


def write_start_log(entrypoint="telegram_core.py"):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    line = (
        f"{datetime.now().isoformat()} | "
        f"OWNER={entrypoint} | "
        f"PID={os.getpid()} | "
        f"STATUS=ACTIVE\n"
    )

    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(line)
