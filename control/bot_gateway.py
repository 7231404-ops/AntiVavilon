#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18 // Layer 6: Outbound Communication Gateway
Идемпотентный шлюз доставки уведомлений в Telegram.
"""
import os
import sys
import json
import urllib.request
import urllib.error
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
sys.path.insert(0, str(BASE_DIR))

from core.event_bus import is_already_published, mark_as_published

def load_telegram_credentials():
    token = None
    chat_id = None
    
    # Резервный поиск в .env или config
    env_file = BASE_DIR / ".env"
    if (not token or not chat_id) and env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k in ("TELEGRAM_BOT_TOKEN", "BOT_TOKEN") and not token:
                token = v
            elif k in ("TELEGRAM_CHAT_ID", "CHAT_ID") and not chat_id:
                chat_id = v

    return token, chat_id

def send_message_idempotent(text: str, idempotency_key: str, topic: str = "telegram.outbound") -> bool:
    """
    Отправляет сообщение в Telegram только при отсутствии хэша в published_events.
    """
    if is_already_published(idempotency_key):
        print(f"[-] [BotGateway] Дубликат заблокирован: {idempotency_key[:12]}...")
        return False

    token, chat_id = load_telegram_credentials()
    if not token or not chat_id:
        print("[!] [BotGateway] Ошибка: TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID не заданы.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            if response.status == 200:
                mark_as_published(idempotency_key, topic=topic, target=str(chat_id))
                print(f"[+] [BotGateway] Уведомление успешно доставлено в Telegram [{idempotency_key[:12]}...]")
                return True
            else:
                print(f"[!] [BotGateway] API вернул код {response.status}")
                return False
    except urllib.error.HTTPError as e:
        print(f"[!] [BotGateway] HTTP Error {e.code}: {e.read().decode('utf-8', errors='ignore')}")
        return False
    except Exception as e:
        print(f"[!] [BotGateway] Сетевая ошибка: {e}")
        return False

if __name__ == "__main__":
    import hashlib
    test_hash = hashlib.sha256(b"manual_gateway_test").hexdigest()
    print("[*] Тестирование шлюза Telegram...")
    res = send_message_idempotent("🔔 <b>Citadel A18</b>: Проверка шлюза связи узла ТЧ-20.", idempotency_key=test_hash)
    print(f"Результат: {res}")
