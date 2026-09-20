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

token = None
allowed_chat_id = None

if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            token = line.split("=", 1)[1].strip('"\'')
        elif line.startswith("TELEGRAM_CHAT_ID="):
            allowed_chat_id = line.split("=", 1)[1].strip('"\'')

if not token or not allowed_chat_id:
    print("[-] Ошибка: Настройте .control_channel.env")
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
        return f"🛡️ <b>СУВЕРЕННЫЙ ПУЛЬТ // СТАТУС A18</b>\n<pre>{clean}</pre>"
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
            last_orders = cur.execute('SELECT id, client, price, created_at, seal FROM commercial_artifacts ORDER BY id DESC LIMIT 5').fetchall()
            
            tx_lines = ""
            for o in last_orders:
                tx_lines += f"• #{o[0]} | {o[2]:,} ₸ | {o[1][:18]} | {str(o[4])[:12]}...\n"
                
            return (
                f"📊 <b>ОТЧЁТ КАССЫ ANTIVAVILON (МАТРИЦА A18)</b>\n\n"
                f"• Всего оплачено: <b>{paid[0]} шт.</b>\n"
                f"• Сумма казны: <b>{paid[1] or 0:,} ₸</b>\n"
                f"• В ожидании (UNPAID): <b>{unpaid[0]} шт. ({unpaid[1] or 0:,} ₸)</b>\n\n"
                f"<b>Последние запечатанные транзакции:</b>\n<pre>{tx_lines}</pre>"
            )
    except Exception as e:
        return f"<b>Ошибка чтения казны:</b> {e}"

def cmd_artifacts():
    try:
        certs = list((BASE_DIR / "data/certificates").glob("*.svg"))
        certs.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        txt = f"📦 <b>СУВЕРЕННЫЕ АРТЕФАКТЫ (МАТРИЦА 0+0=1)</b>\nВсего отчеканено: {len(certs)} сертификатов SVG\n\n"
        for c in certs[:5]:
            txt += f"• <code>{c.name}</code> ({c.stat().st_size} bytes)\n"
        return txt
    except Exception as e:
        return f"<b>Ошибка каталога:</b> {e}"

def cmd_issue(args):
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
        return f"<b>B2B ОРДЕР УСПЕШНО ВЫСТАВЛЕН</b>\n<pre>{res}</pre>"
    except Exception as e:
        return f"<b>Ошибка генерации ордера:</b> {e}"

def process_update(update):
    message = update.get("message")
    if not message:
        return
    chat_id = str(message.get("chat", {}).get("id"))
    
    # Отвечаем авторизованному грандмастеру
    if chat_id != allowed_chat_id:
        return

    text = message.get("text", "").strip()
    if not text:
        return

    parts = text.split(maxsplit=1)
    command = parts[0].lower().split("@")[0]
    args = parts[1] if len(parts) > 1 else ""

    print(f"[*] Обработка директивы: {command}", flush=True)

    if command in ("/balance", "/kassa"):
        send_message(chat_id, cmd_balance())
    elif command == "/status":
        send_message(chat_id, cmd_status())
    elif command in ("/artifacts", "/mykeys"):
        send_message(chat_id, cmd_artifacts())
    elif command == "/issue":
        send_message(chat_id, cmd_issue(args))
    elif command in ("/start", "/help"):
        help_msg = (
            "🌟 <b>СУВЕРЕННЫЙ ПУЛЬТ УЗЛА ANTIVAVILON A18</b> 🌟\n\n"
            "Доступные директивы управления:\n"
            "• /balance (или /kassa) — Аудит реальной казны (150,166 ₸ / 15 PAID)\n"
            "• /status — Проверка 5/5 служб и самоисцеление\n"
            "• /artifacts — Каталог выпущенных сертификатов SVG\n"
            "• /issue [Название] [Сумма] — Выставить B2B-ордер с уникальной копейкой"
        )
        send_message(chat_id, help_msg)

def main():
    print("[*] Telegram-пульт A18 запущен (Long Polling)...", flush=True)
    offset = 0
    while True:
        try:
            url = f"{API_URL}/getUpdates?offset={offset}&timeout=20"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for update in data.get("result", []):
                    offset = update["update_id"] + 1
                    process_update(update)
        except Exception as e:
            time.sleep(3)

if __name__ == "__main__":
    main()
