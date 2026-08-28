import os
import requests
from a18_control_center import generate_status_report

BASE_DIR = os.path.expanduser("~/AntiVavilon")
ENV_PATH = os.path.join(BASE_DIR, ".env")

def load_env():
    config = {}
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    config[k.strip()] = v.strip().strip('"').strip("'")
    return config

def dispatch_tg_report():
    env = load_env()
    token = env.get("TELEGRAM_BOT_TOKEN")
    chat_id = env.get("TELEGRAM_ADMIN_CHAT_ID")
    if token and chat_id:
        text = f"<code>{generate_status_report()}</code>"
        try:
            requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"}, timeout=10)
        except Exception:
            pass

if __name__ == "__main__":
    dispatch_tg_report()
