import subprocess
import re
import os
import requests
import time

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

ENV = load_env()
TOKEN = ENV.get("TELEGRAM_BOT_TOKEN", "REDACTED_TG_TOKEN")
ADMIN_ID = ENV.get("TELEGRAM_ADMIN_CHAT_ID", "")

def start_tunnel():
    cmd = "cloudflared tunnel --url http://127.0.0.1:8888"
    proc = subprocess.Popen(cmd, shell=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    
    url = None
    for _ in range(30):
        line = proc.stderr.readline()
        match = re.search(r'https://[-a-zA-Z0-9.]+\.trycloudflare\.com', line)
        if match:
            url = match.group(0)
            break
        time.sleep(0.5)

    if url and ADMIN_ID:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={
            "chat_id": ADMIN_ID,
            "text": f"🌐 <b>ПУБЛИЧНЫЙ HTTPS-ТУННЕЛЬ АКТИВИРОВАН!</b>\n\n• Витрина и Радио-102 доступны во внешнем интернете:\n👉 <code>{url}</code>",
            "parse_mode": "HTML"
        })
    return url

if __name__ == "__main__":
    start_tunnel()
