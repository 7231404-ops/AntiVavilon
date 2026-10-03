#!/usr/bin/env python3
import os
import sys
import json
import time
import hashlib
import sqlite3
import subprocess
import urllib.request
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path.home() / "AntiVavilon"
ENV_FILE = ROOT_DIR / ".control_channel.env"

TOKEN = ""
CHAT_ID = ""

if ENV_FILE.exists():
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip().upper()
        v = v.strip().strip('"').strip("'")
        if any(t in k for t in ["TOKEN", "BOT"]):
            if not TOKEN: TOKEN = v
        if any(c in k for c in ["CHAT", "CHANNEL", "ADMIN", "USER_ID"]):
            if not CHAT_ID: CHAT_ID = v

if not TOKEN or not CHAT_ID:
    print("[-] Ошибка: TELEGRAM_BOT_TOKEN или CHAT_ID не найдены в .control_channel.env")
    sys.exit(1)

def get_slot_name():
    hour = datetime.now().hour
    if 5 <= hour < 11:
        return "УТРЕННИЙ ПУЛЬС (08:00)"
    elif 11 <= hour < 17:
        return "ДНЕВНОЙ ДОКЛАД (14:00)"
    else:
        return "ВЕЧЕРНЯЯ РЕВИЗИЯ (21:00)"

def check_radio_port():
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.6)
            res = s.connect_ex(("127.0.0.1", 8088))
            return "🟢 АКТИВЕН (:8088 • 432 Гц)" if res == 0 else "🔴 ОСТАНОВЛЕН"
    except Exception:
        return "🔴 ОШИБКА СОКЕТА" 

def check_bot_status():
    try:
        out = subprocess.check_output("pgrep -f bot_showcase.py", shell=True).decode().strip()
        return f"🟢 В СЕТИ (PID {out.split()[0]})" if out else "🔴 СБОЙ"
    except Exception:
        return "🔴 ВЫКЛЮЧЕН"

def get_battery_info():
    try:
        out = subprocess.check_output("termux-battery-status 2>/dev/null", shell=True).decode()
        data = json.loads(out)
        pct = data.get("percentage", "N/A")
        status = data.get("status", "N/A")
        plugged = data.get("plugged", "UNPLUGGED")
        temp = data.get("temperature", 0)
        return f"{pct}% ({status}, {plugged}, {temp}°C)"
    except Exception:
        return "Автономное питание (OK)"

def get_db_stats():
    db_path = ROOT_DIR / "antivavilon.db"
    if not db_path.exists():
        return "БД инициализирована (0 записей)"
    try:
        con = sqlite3.connect(str(db_path))
        cur = con.cursor()
        cur.execute("SELECT count(*) FROM commercial_artifacts")
        tables = cur.fetchone()[0]
        cur.close()
        con.close()
        h = hashlib.sha256(db_path.read_bytes()).hexdigest()[:8]
        return f"Артефактов: {tables} | Пломба SHA: `{h}`"
    except Exception as e:
        return f"Доступна ({e})"

def build_report():
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    slot = get_slot_name()
    radio = check_radio_port()
    bot = check_bot_status()
    batt = get_battery_info()
    db = get_db_stats()
    
    text = (
        f"⚡ <b>ДОКЛАД УЗЛА TCH-20 // {slot}</b>\n\n"
        f"📍 <b>Локация:</b> Костанай (KZ)\n"
        f"⏱ <b>Время отчёта:</b> <code>{now_str}</code>\n"
        f"🛡 <b>Принцип:</b> 0 + 0 = 1 (Славянский спас)\n\n"
        f"📡 <b>Радио-102 (432 Гц):</b> {radio}\n"
        f"🤖 <b>Шлюз витрины:</b> {bot}\n"
        f"🔋 <b>Энергоконтур:</b> {batt}\n"
        f"💾 <b>Казначейская база:</b> {db}\n\n"
        f"<i>Контур на страже. Саморегуляция штатная.</i>"
    )
    return text

def send_to_channel(text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            res = json.loads(resp.read().decode())
            if res.get("ok"):
                print("[+] Доклад успешно доставлен в канал управления.")
            else:
                print(f"[-] Ошибка отправки: {res}")
    except Exception as e:
        print(f"[-] Сбой сети/доставки: {e}")

if __name__ == "__main__":
    rep = build_report()
    send_to_channel(rep)
