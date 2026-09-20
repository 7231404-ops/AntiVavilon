#!/usr/bin/env python3
import json
import os
import re
import sqlite3
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "antivavilon.db"
ENV_FILE = Path.home() / ".control_channel.env"

# Чтение переменных окружения
token = None
allowed_chat_id = None

if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            token = line.split("=", 1)[1].strip('"\'')
        elif line.startswith("TELEGRAM_CHAT_ID="):
            allowed_chat_id = line.split("=", 1)[1].strip('"\'')

if not token or not allowed_chat_id or token == "ВАШ_ТОКЕН_БОТА":
    print("[-] Ошибка: Настройте TELEGRAM_BOT_TOKEN и TELEGRAM_CHAT_ID в ~/.control_channel.env")
    exit(1)

API_URL = f"https://api.telegram.org/bot{token}"

def send_message(chat_id, text, parse_mode="HTML"):
    try:
        data = urllib.parse.urlencode({
            "chat_id": chat_id,
            "text": text,
            "parse_mode": parse_mode
        }).encode("utf-8")
        req = urllib.request.Request(f"{API_URL}/sendMessage", data=data)
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        print(f"[-] Ошибка отправки TG: {e}", flush=True)

def cmd_status():
    try:
        raw = subprocess.check_output([str(BASE_DIR / "remote_status.sh")], text=True, timeout=10)
        clean = re.sub(r"\x1B\[([0-9]{1,2}(;[0-9]{1,2})?)?[mGK]", "", raw)
        return f"<b>СУВЕРЕННЫЙ ПУЛЬТ // СТАТУС</b>\n<pre>{clean}</pre>"
    except Exception as e:
        return f"<b>Ошибка выполнения remote_status.sh:</b> {e}"

def cmd_balance():
    if not DB_PATH.exists():
        return "<b>[!] База antivavilon.db не найдена</b>"
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cur = conn.cursor()
            paid = cur.execute('SELECT COUNT(*), SUM(price) FROM commercial_artifacts WHERE status = "PAID"').fetchone()
            unpaid = cur.execute('SELECT COUNT(*), SUM(price) FROM commercial_artifacts WHERE status = "ISSUED_UNPAID"').fetchone()
            return (
                f"<b>КАЗНА УЗЛА ANTIVAVILON</b>\n\n"
                f"• Запечатано (PAID): <b>{paid[0]} шт.</b> | <b>{paid[1] or 0} KZT</b>\n"
                f"• В ожидании (UNPAID): <b>{unpaid[0]} шт.</b> | <b>{unpaid[1] or 0} KZT</b>"
            )
    except Exception as e:
        return f"<b>Ошибка чтения казны:</b> {e}"

def cmd_issue(args):
    # Формат: /issue [Компания] [Сумма]
    company = "B2B Client"
    price = 50000
    if args:
        parts = args.split()
        if parts[-1].isdigit():
            price = int(parts[-1])
            company = " ".join(parts[:-1]) if len(parts) > 1 else company
        else:
            company = " ".join(parts)
            
    try:
        cmd = [str(BASE_DIR / "business_engine.py"), company, "Директор"]
        res = subprocess.check_output(cmd, text=True, timeout=10)
        return f"<b>ОРДЕР УСПЕШНО ВЫСТАВЛЕН</b>\n<pre>{res}</pre>"
    except Exception as e:
        return f"<b>Ошибка генерации ордера:</b> {e}"

def process_update(update):
    message = update.get("message")
    if not message:
        return
    chat_id = str(message.get("chat", {}).get("id"))
    if chat_id != allowed_chat_id:
        return

    text = message.get("text", "").strip()
    if not text:
        return

    parts = text.split(maxsplit=1)
    command = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""

    print(f"[*] Получена команда TG: {command}", flush=True)

    if command in ("/status", "/status@bot"):
        send_message(chat_id, cmd_status())
    elif command in ("/balance", "/balance@bot"):
        send_message(chat_id, cmd_balance())
    elif command in ("/issue", "/issue@bot"):
        send_message(chat_id, cmd_issue(args))
    elif command in ("/help", "/start"):
        help_msg = (
            "<b>ПУЛЬТ ДИСТАНЦИОННОГО УПРАВЛЕНИЯ A18</b>\n\n"
            "Доступные директивы:\n"
            "• <code>/status</code> — Диагностика и самоисцеление 4/4 служб\n"
            "• <code>/balance</code> — Сводка казны и открытых ордеров\n"
            "• <code>/issue [Название] [Сумма]</code> — Генерация B2B ордера\n"
            "• <code>/help</code> — Это меню"
        )
        send_message(chat_id, help_msg)

def main():
    print("[*] Демон Telegram-пульта запущен...", flush=True)
    offset = 0
    while True:
        try:
            url = f"{API_URL}/getUpdates?offset={offset}&timeout=20"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for update in data.get("result", []):
                    offset = update["update_id"] + 1
                    process_update(update)
        except Exception as e:
            time.sleep(5)

if __name__ == "__main__":
    main()
