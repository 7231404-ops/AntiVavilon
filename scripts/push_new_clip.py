#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import urllib.request
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
FINAL = BASE / "data/Radio102_Cinematic_New.mp4"

conf = {}
env_file = BASE / ".control_channel.env"
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            conf[k.strip()] = v.strip().strip('"').strip("'").strip()

token = conf.get("SALES_BOT_TOKEN") or conf.get("TELEGRAM_BOT_TOKEN")
chat_id = conf.get("CONTROL_CHAT_ID") or conf.get("TELEGRAM_CHAT_ID")

caption = (
    "📻 <b>РАДИО-102 | УТРЕННИЙ КИНО-ЭФИР</b>\n"
    "<i>Студия ТЧ-20 • Костанай</i>\n\n"
    "✨ Атмосферный студийный Lo-Fi • Нейро-синтез Цитадели A18\n"
    "#радио102 #костанай #lofi #shorts #antivavilon"
)

boundary = "----WebKitCitadelRadio102"
body = bytearray()
body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n".encode("utf-8"))
body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"caption\"\r\n\r\n{caption}\r\n".encode("utf-8"))
body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"parse_mode\"\r\n\r\nHTML\r\n".encode("utf-8"))
body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"radio102_lofi.mp4\"\r\nContent-Type: video/mp4\r\n\r\n".encode("utf-8"))
body.extend(FINAL.read_bytes())
body.extend(f"\r\n--{boundary}--\r\n".encode("utf-8"))

url = f"https://api.telegram.org/bot{token}/sendVideo"
req = urllib.request.Request(
    url,
    data=bytes(body),
    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
)

print("📡 Отправка ролика в Telegram-канал...")
with urllib.request.urlopen(req, timeout=60) as resp:
    print("🚀 УСПЕХ: Ролик доставлен в Telegram!")
