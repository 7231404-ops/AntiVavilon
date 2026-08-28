#!/usr/bin/env python3
"""Следит за canonical_writer_guard.jsonl, оповещает о DENY и CANONICAL_WRITE, отправляет в Telegram, ротирует логи."""

import json, time, os, gzip, shutil
from pathlib import Path
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import URLError

GUARD_LOG = Path(__file__).resolve().parent / "canonical_writer_guard.jsonl"
ALERT_LOG = Path(__file__).resolve().parent / "guard_alerts.log"
SELF_CHECK = Path(__file__).resolve().parent / "check_guard_integrity.py"

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

MAX_ALERT_LOG_SIZE = 5 * 1024 * 1024
MAX_GUARD_LOG_SIZE = 10 * 1024 * 1024

last_position = 0
seen_deny_ids = set()
last_write_alert = {}

def send_telegram(text: str):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = json.dumps({"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown"}).encode()
    try:
        req = Request(url, data=data, headers={"Content-Type": "application/json"})
        urlopen(req, timeout=5)
    except Exception as e:
        print(f"Telegram send failed: {e}")

def send_alert(text: str):
    timestamp = datetime.now(timezone.utc).isoformat()
    with open(ALERT_LOG, "a") as f:
        f.write(f"{timestamp} {text}\n")
    send_telegram(f"GUARD DENY: {text}")
    if os.system("command -v termux-notification >/dev/null 2>&1") == 0:
        os.system(f'termux-notification --title "GUARD DENY" --content "{text}"')

def rotate_log_if_needed(path: Path, max_size: int):
    if not path.exists() or path.stat().st_size <= max_size:
        return
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    archive_name = path.with_suffix(f".{date_str}.log.gz")
    with open(path, "rb") as f_in, gzip.open(archive_name, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    path.write_text("")
    print(f"Log rotated: {path} -> {archive_name}")

if SELF_CHECK.exists():
    os.system(f"python3 {SELF_CHECK}")

print("Guard Watchdog started (v4 with Telegram)...")
while True:
    rotate_log_if_needed(ALERT_LOG, MAX_ALERT_LOG_SIZE)
    rotate_log_if_needed(GUARD_LOG, MAX_GUARD_LOG_SIZE)
    if not GUARD_LOG.exists():
        time.sleep(5)
        continue
    with open(GUARD_LOG, "r") as f:
        f.seek(last_position)
        for line in f:
            try:
                event = json.loads(line)
                event_type = event.get("event", "")
                artifact = event.get("artifact", "")
                writer = event.get("writer_id", "")
                ts = event.get("timestamp", "")
                if "DENY" in event_type:
                    deny_id = f"{ts}_{writer}_{artifact}"
                    if deny_id not in seen_deny_ids:
                        seen_deny_ids.add(deny_id)
                        msg = f"DENY {artifact} by {writer} at {ts} reason: {event_type}"
                        print(msg)
                        send_alert(msg)
                elif event_type == "CANONICAL_WRITE":
                    try:
                        hour_key = ts[:13] + artifact
                        if hour_key not in last_write_alert:
                            last_write_alert[hour_key] = True
                            msg = f"CANONICAL WRITE {artifact} by {writer} at {ts} hash={event.get('content_sha256','')[:12]}"
                            send_telegram(msg)
                    except Exception:
                        pass
            except json.JSONDecodeError:
                pass
        last_position = f.tell()
    time.sleep(3)
