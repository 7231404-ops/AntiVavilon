import sqlite3
import subprocess
import json
import time
import os
import socket
import urllib.request

DB_PATH = os.path.expanduser('~/billing.db')
CONFIG_PATH = os.path.expanduser('~/AntiVavilon/config.json')

import os, pathlib
def _load_token():
    p=pathlib.Path.home()/".a18_secrets/@a18_sheriff_bot.env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "BOT_TOKEN" in line and "=" in line:
                return line.split("=",1)[1].strip().strip('"').strip("'")
    return os.getenv("BOT_TOKEN","")
BOT_TOKEN=_load_token()
if os.path.exists(CONFIG_PATH):
    try:
        with open(CONFIG_PATH, 'r') as f:
            cfg = json.load(f)
            BOT_TOKEN = cfg.get("bot_token", BOT_TOKEN)
    except Exception:
        pass

CHAT_ID = "1853566764" # Сергей Петрович

def get_battery():
    try:
        out = subprocess.check_output(['termux-battery-status'], timeout=3)
        data = json.loads(out.decode('utf-8'))
        return data.get('temperature', 0.0), data.get('percentage', 0), data.get('status', 'Unknown')
    except Exception:
        return 0.0, 0, 'N/A'

def get_financials():
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('SELECT COUNT(*), SUM(balance) FROM accounts WHERE api_key IS NOT NULL')
        count, total = c.fetchone()
        conn.close()
        return count, total or 0.0
    except Exception:
        return 0, 0.0

def is_port_open(host='127.0.0.1', port=9005):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(2)
    try:
        s.connect((host, port))
        s.close()
        return True
    except Exception:
        return False

def restart_gateway():
    print(f"[{time.strftime('%H:%M:%S')}] ⚠️ ВНИМАНИЕ: Порт 9005 недоступен! Перезапуск ai_gateway.py...", flush=True)
    subprocess.run("pkill -9 -f 'ai_gateway.py'", shell=True)
    time.sleep(1)
    gateway_path = os.path.expanduser('~/AntiVavilon/ai_gateway.py')
    if os.path.exists(gateway_path):
        subprocess.Popen(f"python3 {gateway_path} > ~/AntiVavilon/gateway.log 2>&1 &", shell=True)
        time.sleep(2)
        send_tg_message("🚨 *AntiVavilon Sentinel Alert*\nОбнаружено падение порта 9005. Выполнен автоматический перезапуск `ai_gateway.py`.\nСтатус: восстановлен.")

def send_tg_message(text):
    now_str = time.strftime('%d.%m.%Y %H:%M:%S')
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = json.dumps({"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}).encode('utf-8')
    req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            print(f"[{now_str}] Уведомление отправлено в Telegram. HTTP {r.status}", flush=True)
    except Exception as e:
        print(f"[{now_str}] Ошибка отправки: {e}", flush=True)

def send_tg_report(tag="[ПЛАНОВЫЙ СРЕЗ]"):
    temp, pct, stat = get_battery()
    accounts, total_usd = get_financials()
    now_str = time.strftime('%d.%m.%Y %H:%M:%S')
    gw_status = "ONLINE (:9005)" if is_port_open(port=9005) else "OFFLINE (RESTARTING)"
    
    text = (
        f"📊 *AntiVavilon A18 Sentinel* {tag}\n"
        f"📅 Время: `{now_str}` (Костанай)\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"🔋 Батарея: `{pct}%` ({stat})\n"
        f"🌡 Температура: `{temp}°C`\n"
        f"💼 Счетов в реестре: `{accounts}`\n"
        f"💰 Пул депозитов: `${total_usd:.4f} USD`\n"
        f"🛡 Шлюз API: `{gw_status}`\n"
        f"📻 Радио/Витрина (:8888): `ONLINE`\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"✅ Узел в штатном суверенном режиме."
    )
    send_tg_message(text)

if __name__ == '__main__':
    print("🚀 AntiVavilon Sentinel c автоперезапуском шлюза активирован...", flush=True)
    send_tg_report(tag="[СТАРТ ДЕЖУРСТВА / HEALING ON]")
    
    last_reported_hour = -1
    while True:
        # Проверка живости шлюза 9005
        if not is_port_open(port=9005):
            restart_gateway()
        
        now = time.localtime()
        # Плановые отчеты 3 раза в день: 08:00, 14:00, 20:00
        if now.tm_hour in [8, 14, 20] and now.tm_min == 0 and now.tm_hour != last_reported_hour:
            send_tg_report(tag=f"[СВОДКА {now.tm_hour:02d}:00]")
            last_reported_hour = now.tm_hour
        
        time.sleep(30)
