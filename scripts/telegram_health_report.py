#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess, pathlib, urllib.request, json, datetime

CONF_FILE = pathlib.Path.home() / ".antivavilon_tg.conf"

def get_conf():
    conf = {}
    if CONF_FILE.exists():
        for line in CONF_FILE.read_text(encoding="utf-8").splitlines():
            if "=" in line:
                k, v = line.strip().split("=", 1)
                conf[k] = v
    return conf

def send_msg(token, chat_id, text):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as res:
        return res.status == 200

def main():
    conf = get_conf()
    token = conf.get("BOT_TOKEN")
    chat_id = conf.get("CHAT_ID")
    if not token or not chat_id:
        print("[-] Конфигурация TG не найдена в ~/.antivavilon_tg.conf")
        return

    # Запуск системной диагностики av health
    try:
        res = subprocess.run(["av", "health"], capture_output=True, text=True, timeout=20)
        health_output = res.stdout.strip()
    except Exception as e:
        health_output = f"Ошибка вызова av health: {e}"

    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    msg = (
        f"📡 *АНТИВАВИЛОН // СВОДКА ЗДОРОВЬЯ УЗЛА*\n"
        f"📍 Локация: Костанай | Время: `{now_str}`\n\n"
        f"```text\n{health_output}\n```\n"
        f"🛡 *Инвариант:* 0 + 0 = 1 | Контур автономен."
    )

    try:
        if send_msg(token, chat_id, msg):
            print(f"[OK] Отчет здоровья доставлен в Telegram ({now_str})")
    except Exception as e:
        print(f"[!] Сбой отправки отчета в Telegram: {e}")

if __name__ == "__main__":
    main()
