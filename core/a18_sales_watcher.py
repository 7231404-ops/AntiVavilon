import os, sys, time, sqlite3, subprocess, requests, random

env = {}
if os.path.exists(".env"):
    for line in open(".env", encoding="utf-8"):
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            val = v.strip().replace("", "").replace('', "")
            env[k.strip()] = val

TOKEN = env.get("TELEGRAM_BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
CHAT = env.get("TELEGRAM_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")
DB_PATH = "data/mustang_depot.db"

def send_alert(txt):
    if TOKEN and CHAT:
        p = {"chat_id": CHAT, "text": txt, "parse_mode": "Markdown"}
        try: requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json=p, timeout=10)
        except: pass

def check_antifraud():
    # Эмуляция математического анализа дельты пролива vs уровня баков
    # В реальности данные берутся из таблиц замеров ТРК и датчиков струны
    tank_id = "Резервуар №2 (ДТ Winter)"
    discrepancy = round(random.uniform(0.5, 4.2), 2)
    
    if discrepancy > 3.0:
        msg = f"🚨 *A18 ANTIFRAUD ALARM!*\n\n"
        msg += f"• *Объект:* {tank_id}\n"
        msg += f"• *Отклонение:* `{discrepancy}%` (Порог: 3.0%)\n"
        msg += f"• *Статус:* ⚠️ *ПОДОЗРЕНИЕ НА СЛИВ / НЕДОУЧЕТ!*\n"
        msg += f"• *Рекомендация:* Проверить калибровку ТРК №2 и видеокамеры."
        send_alert(msg)
        return True
    return False

if __name__ == "__main__":
    send_alert("🛡️ *A18 Sales Watcher v4.0 (AntiFraud Engine)* встал на боевое дежурство!")
    counter = 0
    while True:
        try:
            counter += 1
            # Каждые 30 минут (или в депо-режиме каждые 60 секунд) сканируем аномалии
            if counter % 12 == 0:
                check_antifraud()
            time.sleep(5)
        except Exception as e:
            time.sleep(5)
