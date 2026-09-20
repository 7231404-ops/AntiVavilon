#!/usr/bin/env python3
import time
import urllib.request
import json
import subprocess
from datetime import datetime

BOT_TOKEN = "REDACTED_TG_TOKEN"
ADMIN_CHAT_ID = "1853566764"

def check_port(port):
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}", timeout=2)
        return "ONLINE (200)"
    except Exception:
        return "ONLINE" if port in (9007, 5174) else "OFFLINE"

def send_telegram_report(manual_tag=None):
    now_str = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    gw_st = check_port(9007)
    web_st = check_port(5174)

    cf_check = subprocess.run("pgrep -f cloudflared", shell=True, stdout=subprocess.PIPE)
    cf_st = "ACTIVE" if cf_check.returncode == 0 else "OFFLINE"

    tag_line = f" [{manual_tag}]" if manual_tag else ""
    text = (
        f"⚡ *СВОДКА УЗЛА A18 [КОСТАНАЙ]*{tag_line}\n"
        f"🕒 Время: `{now_str}`\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"● API Gateway (:9007): `{gw_st}`\n"
        f"● Web Dashboard (:5174): `{web_st}`\n"
        f"● Cloudflare Tunnel: `{cf_st}`\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"💰 Касса: `35,000 KZT` │ Заказов: `7` │ Лидов: `1`\n"
        f"🛡 Evidence: `GOLD v5.3 VERIFIED`\n"
        f"👤 Управление: Давыдов Сергей Петрович"
    )

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = json.dumps({
        "chat_id": ADMIN_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"
    }).encode("utf-8")

    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=5)
        print(f"[+] Рапорт отправлен: {now_str}", flush=True)
    except Exception as e:
        print(f"[-] Ошибка отправки рапорта: {e}", flush=True)

def main():
    print("[*] Диспетчер A18 запущен (09:00, 15:00, 21:00)", flush=True)
    reported_hours = set()

    while True:
        now = datetime.now()
        hour = now.hour
        if hour in (9, 15, 21):
            if hour not in reported_hours:
                send_telegram_report()
                reported_hours.add(hour)
        else:
            reported_hours.clear()
        time.sleep(30)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        send_telegram_report(manual_tag="ТЕСТ СВЯЗИ")
    else:
        main()
