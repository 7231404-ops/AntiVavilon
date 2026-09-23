#!/usr/bin/env python3
"""Ежедневный отчёт по Canonical Writer Guard."""
import json, os, hashlib, sys
from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.request import Request, urlopen

PROJECT = Path(__file__).resolve().parents[1]
GUARD_LOG = PROJECT / "modules/a18_market_validation/authority/canonical_writer_guard.jsonl"
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

def send_telegram(text):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram not configured, printing report:")
        print(text)
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = json.dumps({"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown"}).encode()
    try:
        req = Request(url, data=data, headers={"Content-Type": "application/json"})
        urlopen(req, timeout=10)
    except Exception as e:
        print(f"Failed to send Telegram: {e}")

def main():
    yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
    if not GUARD_LOG.exists():
        send_telegram("⚠️ Guard log missing")
        return

    events = []
    with open(GUARD_LOG) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    events.append(json.loads(line))
                except:
                    pass

    # Фильтр за последние 24 часа
    recent = [e for e in events if e.get("timestamp", "").startswith(yesterday)]
    if not recent:
        send_telegram("No guard events in the last 24 hours.")
        return

    authorizes = sum(1 for e in recent if e.get("event") == "AUTHORIZE")
    writes = sum(1 for e in recent if e.get("event") == "CANONICAL_WRITE")
    denys = sum(1 for e in recent if "DENY" in e.get("event", ""))
    integrity = "✓" if 0 == os.system(f"python3 {PROJECT}/modules/a18_market_validation/authority/check_guard_integrity.py > /dev/null 2>&1") else "❌"

    report = (
        f"📊 *Daily Guard Report* ({yesterday})\n"
        f"Authorizations: {authorizes}\n"
        f"Canonical writes: {writes}\n"
        f"Denies: {denys}\n"
        f"Integrity: {integrity}\n"
        f"Watchdog: {'running' if os.system('pgrep -f guard_watchdog.py > /dev/null 2>&1') == 0 else 'stopped'}"
    )
    send_telegram(report)

if __name__ == "__main__":
    main()
