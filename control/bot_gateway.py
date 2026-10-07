#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18 // Layer 7: Telegram Gateway (Idempotent)
Адаптер вывода сообщений с защитой от дублирования.
"""
import sys
import json
import hashlib
import urllib.request
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
sys.path.insert(0, str(BASE_DIR))

from core.event_bus import is_already_published, mark_as_published, record_audit

ENV_FILE = BASE_DIR / ".control_channel.env"

def load_credentials():
    conf = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                conf[k.strip()] = v.strip().strip('"').strip("'").strip()
    return conf.get("SALES_BOT_TOKEN") or conf.get("TELEGRAM_BOT_TOKEN"), \
           conf.get("CONTROL_CHAT_ID") or conf.get("TELEGRAM_CHAT_ID")

def send_message_idempotent(text: str, idempotency_key: str = None) -> bool:
    token, chat_id = load_credentials()
    if not token or not chat_id:
        print("[!] Ошибка: Telegram-токены не настроены.")
        return False

    key = idempotency_key or hashlib.sha256(text.encode("utf-8")).hexdigest()
    if is_already_published(key):
        print(f"[-] Дубликат отклонен ядром (Key: {key[:12]}...). Отправка отменена.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({"chat_id": chat_id, "text": text, "parse_mode": "HTML"}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})

    try:
        with urllib.request.urlopen(req, timeout=15):
            mark_as_published(key, topic="telegram.text", target=str(chat_id))
            print(f"[+] Сообщение успешно отправлено и зафиксировано (Key: {key[:12]}...)")
            return True
    except Exception as e:
        print(f"[!] Ошибка отправки в TG: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_text = " ".join(sys.argv[1:])
        send_message_idempotent(test_text)
    else:
        print("Использование: python3 bot_gateway.py 'Текст сообщения'")
