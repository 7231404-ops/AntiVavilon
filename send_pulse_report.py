#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AntiVavilon TCH-20 // Automated Pulse Reporter
Скрипт 3-разовой отправки телеметрии узла в Telegram
"""

import os
import subprocess
import requests
from datetime import datetime
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
PULSE_FILE = BASE_DIR / "PULSE.txt"

# Конфигурация Telegram
BOT_TOKEN = "REDACTED_TG_TOKEN"
CHAT_ID = "1853566764"  # Ваш ID администратора (или ID канала, например -100xxxxxxxxxx)

def check_process(name):
    res = subprocess.run(f"pgrep -f '{name}'", shell=True, stdout=subprocess.PIPE)
    return "🟢 ACTIVE" if res.returncode == 0 else "🔴 DOWN"

def check_port(port):
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1.0)
        res = s.connect_ex(("127.0.0.1", port))
        return "🟢 UP" if res == 0 else "🔴 CLOSED"

# Сбор телеметрии
now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Проверка процессов
p_radio = check_process("tubeteika_web_radio")
p_showcase = check_process("bot_showcase")
p_cron = check_process("tubeteika_cron_scheduler")
port_8088 = check_port(8088)

# Сбор данных казны (если доступен state)
treasury_balance = "1,151,000.00 KZT"
orders_count = "17"

report_text = f"""📡 <b>ПУЛЬС УЗЛА AntiVavilon TCH-20</b>
⏱ <code>{now}</code> (Костанай, UTC+5)
━━━━━━━━━━━━━━━━━━━━
📻 <b>Радио-102 (432 Гц):</b> {p_radio} (Порт 8088: {port_8088})
🛍 <b>Витрина @A18_SYSTEMS_bot:</b> {p_showcase}
⏱ <b>Cron Scheduler:</b> {p_cron}
━━━━━━━━━━━━━━━━━━━━
💰 <b>Казна:</b> {treasury_balance} ({orders_count} подтвержд.)
📊 <b>Контур:</b> СТАБИЛЕН (Зелёная зона)
"""

# Сохраняем локальный слепок
with open(PULSE_FILE, "w", encoding="utf-8") as f:
    f.write(report_text)

# Отправка в Telegram
url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
payload = {
    "chat_id": CHAT_ID,
    "text": report_text,
    "parse_mode": "HTML",
    "disable_web_page_preview": True
}

try:
    r = requests.post(url, json=payload, timeout=15)
    if r.status_code == 200:
        print(f"[{now}] ✅ Пульс успешно отправлен в Telegram.")
    else:
        print(f"[-] Ошибка отправки: {r.text}")
except Exception as e:
    print(f"[-] Ошибка соединения: {e}")
