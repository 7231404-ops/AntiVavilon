#!/usr/bin/env python3
import time
import json
import urllib.request
import subprocess
import os

BOT_TOKEN = "REDACTED_TG_TOKEN"
ALLOWED_CHAT_ID = 1853566764
OFFSET = 0

def send_msg(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = json.dumps({"chat_id": ALLOWED_CHAT_ID, "text": text, "parse_mode": "HTML"}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=10)
    except Exception:
        pass

def handle_cmd(cmd):
    if cmd == "/status":
        gw = "UP" if subprocess.run("curl -s --max-time 2 http://127.0.0.1:9007/ >/dev/null", shell=True).returncode == 0 else "DOWN"
        web = "UP" if subprocess.run("curl -s --max-time 2 http://127.0.0.1:5174/ >/dev/null", shell=True).returncode == 0 else "DOWN"
        cf = "ONLINE" if subprocess.run("pgrep -f cloudflared >/dev/null", shell=True).returncode == 0 else "OFFLINE"
        return f"⚡ <b>[СТАТУС УЗЛА A18]</b>\n• Gateway :9007 ➔ <b>{gw}</b>\n• WebApp :5174 ➔ <b>{web}</b>\n• Cloudflared ➔ <b>{cf}</b>\n📍 Kostanay TCH-20"
    elif cmd == "/kassa":
        try:
            with open(os.path.expanduser("~/AntiVavilon/LEDGER_SNAPSHOT.md"), "r", encoding="utf-8") as f:
                lines = [l for l in f if "ORD-" in l]
                cnt = len(lines)
                bal = cnt * 5000
                return f"💰 <b>[КАССА УЗЛА]</b>\n• Баланс: <b>{bal:,} KZT</b>\n• Заказов: <b>{cnt}</b>\n• Лидов: <b>1</b>"
        except Exception:
            return "⚠️ Реестр недоступен"
    elif cmd == "/restart":
        subprocess.Popen("bash ~/AntiVavilon/node_runner.sh", shell=True)
        return "🔄 Команда перезапуска контура отдана!"
    return None

def main():
    global OFFSET
    while True:
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates?offset={OFFSET}&timeout=20"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for update in data.get("result", []):
                    OFFSET = update["update_id"] + 1
                    msg = update.get("message", {})
                    chat_id = msg.get("chat", {}).get("id")
                    text = msg.get("text", "").strip()
                    if chat_id == ALLOWED_CHAT_ID and text.startswith("/"):
                        reply = handle_cmd(text)
                        if reply:
                            send_msg(reply)
        except Exception:
            time.sleep(5)

if __name__ == "__main__":
    main()
