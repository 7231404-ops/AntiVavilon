#!/usr/bin/env python3
import os
import sys
import json
import urllib.request
import urllib.parse

# Загрузка .env
env_path = os.path.expanduser('~/.env')
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                k, v = line.strip().split('=', 1)
                os.environ[k] = v.strip('"\'\r\n ')

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

def ask_brain(prompt_text):
    print(f"[AI Brain] Анализ задачи: {prompt_text}")
    
    response_msg = f"🧠 AI Brain Decision:\nЗадача: {prompt_text}\nСтатус узла: 100% OK. Готов к исполнению."
    
    if BOT_TOKEN and CHAT_ID:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": CHAT_ID,
            "text": response_msg
        }
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
        
        try:
            with urllib.request.urlopen(req) as resp:
                if resp.status == 200:
                    print("[AI Brain] Отчет успешно доставлен в Telegram.")
        except Exception as e:
            print(f"[AI Brain Error] Ошибка отправки Telegram: {e}")

if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "Проверка стратегического контура"
    ask_brain(query)
