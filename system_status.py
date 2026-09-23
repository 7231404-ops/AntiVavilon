import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path.home() / ".env")
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

#!/usr/bin/env python3
import json
import subprocess
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR / "public" / "system_status.json"

PROCESSES = [
    ("remote_bot", "remote_bot.py"),
    ("tron_watcher", "tron_watcher.py"),
    ("cloudflared", "cloudflared tunnel run"),
    ("darkhttpd_static", "darkhttpd . --port 8080"),
    ("darkhttpd_api", "darkhttpd . --port 1517"),
    ("gateway", "gateway.py"),
    ("watchdog", "watchdog_v2.py"),
    ("learning_loop", "a18_learning_loop_v2.py"),
    ("v1_proxy", "v1_proxy.py"),
    ("ai_gateway", "a18-ai-gateway"),
]

def is_running(pattern: str) -> bool:
    try:
        res = subprocess.run(["pgrep", "-f", pattern], capture_output=True, text=True)
        return bool(res.stdout.strip())
    except Exception:
        return False

def collect():
    services = []
    for name, pattern in PROCESSES:
        services.append({
            "name": name,
            "pattern": pattern,
            "running": is_running(pattern),
        })

    data = {
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "services": services,
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Status written to {OUTPUT}")
    return data

if __name__ == "__main__":
    collect()
