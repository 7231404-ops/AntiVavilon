import os
import subprocess
import time
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

BASE_DIR = os.path.expanduser("~/AntiVavilon")
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

SERVICES = {
    "bot_funnel_server.py": {
        "cmd": f"python3 {BASE_DIR}/bot_funnel_server.py",
        "log": f"{LOG_DIR}/bot.log"
    },
    "a18_control_dispatcher.py": {
        "cmd": f"python3 {BASE_DIR}/a18_control_dispatcher.py",
        "log": f"{LOG_DIR}/dispatcher.log"
    },
    "kaspi_webhook.py": {
        "cmd": f"python3 -u {BASE_DIR}/kaspi_webhook.py",
        "log": f"{LOG_DIR}/kaspi.log"
    },
    "a18_admin_bot.py": {
        "cmd": f"python3 {BASE_DIR}/a18_admin_bot.py",
        "log": f"{LOG_DIR}/admin.log"
    }
}

def send_alert(service_name):
    if not (BOT_TOKEN and ADMIN_ID):
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendMessage"
    text = (
        f"🚨 **[A18 AUTO-HEALER] ВОССТАНОВЛЕНИЕ ПРОЦЕССА**\n\n"
        f"⚠️ Обнаружено падение модуля: `{service_name}`\n"
        f"⚙️ Статус: **Успешно перезапущен в фоне**\n"
        f"🕒 Время: `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`"
    )
    try:
        requests.post(url, data={
            "chat_id": str(ADMIN_ID).strip(),
            "text": text,
            "parse_mode": "Markdown"
        }, timeout=10)
    except Exception as e:
        print(f"Alert error: {e}")

def check_and_heal():
    for script_name, conf in SERVICES.items():
        res = subprocess.run(["pgrep", "-f", script_name], stdout=subprocess.PIPE, text=True)
        if not res.stdout.strip():
            print(f"[{datetime.now()}] ⚠️ Процесс {script_name} упал. Перезапуск...")
            bg_cmd = f"nohup {conf['cmd']} > {conf['log']} 2>&1 &"
            subprocess.Popen(bg_cmd, shell=True)
            send_alert(script_name)
            time.sleep(1)

if __name__ == "__main__":
    check_and_heal()
