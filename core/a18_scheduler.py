import os, time, subprocess, requests, sqlite3
from datetime import datetime

env = {}
if os.path.exists(".env"):
    for line in open(".env", encoding="utf-8"):
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            val = v.strip().replace("", "").replace('', "")
            env[k.strip()] = val

TOKEN = env.get("TELEGRAM_BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
CHAT = env.get("TELEGRAM_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")

def send_admin(txt):
    if TOKEN and CHAT:
        p = {"chat_id": CHAT, "text": txt, "parse_mode": "Markdown"}
        try: requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json=p, timeout=10)
        except: pass

def send_db_backup():
    db_path = "data/mustang_depot.db"
    if os.path.exists(db_path) and TOKEN and CHAT:
        try:
            url = f"https://api.telegram.org/bot{TOKEN}/sendDocument"
            with open(db_path, "rb") as f:
                requests.post(url, data={"chat_id": CHAT, "caption": "🌙 *[A18 OS BACKUP]* Вечерний слепок базы данных mustang_depot.db"}, files={"document": f}, timeout=30)
        except Exception as e:
            send_admin(f"❌ Ошибка отправки бэкапа: {e}")

def run_morning_routine():
    send_admin("🌅 *[A18 OS OPERATIONAL] Утренний регламент запущен!*\n• Запуск B2B-Радара тендеров...\n• Проверка комплаенса и ГСМ...")
    try: subprocess.Popen(["python3", "modules/a18_radar.py"])
    except Exception as e: send_admin(f"❌ Ошибка утреннего радара: {e}")

if __name__ == "__main__":
    send_admin("⚙️ *Диспетчер Операционки A18 OS v5.4 (с Авто-Бэкапом) запущен!*")
    last_morning = ""
    last_evening = ""
    
    while True:
        now_str = datetime.now().strftime("%H:%M")
        
        if now_str == "09:00" and last_morning != now_str:
            run_morning_routine()
            last_morning = now_str
            
        if now_str == "21:00" and last_evening != now_str:
            send_db_backup()
            last_evening = now_str
            
        time.sleep(30)
