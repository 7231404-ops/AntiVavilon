#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
telegram_gateway.py
Телеграм-шлюз суверенного AI-агента «АнтиВавилон».
Связывает входящие сообщения Telegram с единым ядром process_client_query.
"""

import os
import sys
import time
import requests

sys.path.append(os.path.expanduser("~/AntiVavilon"))
from a18_sovereign_agent import process_client_query

ENV_PATH = os.path.expanduser("~/AntiVavilon/.env")

def load_env_var(var_name):
    val = os.getenv(var_name, "")
    if not val and os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith(f"{var_name}="):
                    val = line.strip().split("=", 1)[1].strip('"\'')
                    break
    return val

TG_TOKEN = load_env_var("TELEGRAM_BOT_TOKEN")

if not TG_TOKEN:
    print("⚠️ Внимание: TELEGRAM_BOT_TOKEN не задан в .env или окружении.")
    print("Добавьте строку: TELEGRAM_BOT_TOKEN=\"ваш_токен_от_BotFather\" в ~/AntiVavilon/.env")
    sys.exit(1)

API_URL = f"https://api.telegram.org/bot{TG_TOKEN}"

def get_updates(offset=None):
    try:
        url = f"{API_URL}/getUpdates?timeout=30"
        if offset:
            url += f"&offset={offset}"
        res = requests.get(url, timeout=35)
        if res.status_code == 200:
            return res.json().get("result", [])
    except Exception as e:
        print(f"[TG Error] {e}")
    return []

def send_message(chat_id, text):
    try:
        requests.post(f"{API_URL}/sendMessage", json={
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "Markdown"
        }, timeout=15)
    except Exception as e:
        print(f"[TG Send Error] {e}")

def main():
    print("🚀 [Telegram Gateway] Запущен. Ожидание входящих лидов...")
    offset = None
    while True:
        updates = get_updates(offset)
        for update in updates:
            offset = update["update_id"] + 1
            if "message" in update and "text" in update["message"]:
                msg = update["message"]
                chat_id = str(msg["chat"]["id"])
                username = msg["chat"].get("username", chat_id)
                user_text = msg["text"].strip()
                
                print(f"\n[Входящее TG @{username} ({chat_id})]: {user_text}")
                
                # Обработка через суверенное ядро агента
                reply = process_client_query("Telegram", chat_id, user_text)
                send_message(chat_id, reply)
                print(f"[Ответ отправлен]:\n{reply[:100]}...")
                
        time.sleep(1)

if __name__ == "__main__":
    main()
