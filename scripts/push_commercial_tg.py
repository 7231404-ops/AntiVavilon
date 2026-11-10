#!/usr/bin/env python3
import os
import sys
import json
import urllib.request

BASE_DIR = os.path.expanduser("~/AntiVavilon")
TOKEN_FILE = os.path.join(BASE_DIR, "data/bot_token.txt")
VIDEO_PATH = os.path.join(BASE_DIR, "media_pipeline/output/promo_kostanay.mp4")
ALLOWED_CHAT_ID = 1853566764

if not os.path.exists(TOKEN_FILE) or not os.path.exists(VIDEO_PATH):
    sys.exit(1)

with open(TOKEN_FILE, "r", encoding="utf-8") as f:
    token = f.read().strip()

url = f"https://api.telegram.org/bot{token}/sendVideo"
boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"

caption = (
    "🎯 <b>ПРОМО-ГЕНЕРАТОР // КОСТАНАЙ</b>\n"
    "──────────────────────\n"
    "• <b>Формат</b>: 9:16 (FullHD 1080x1920 / MP4)\n"
    "• <b>Назначение</b>: WhatsApp-статус / Instagram Reels / TikTok\n"
    "• <b>Себестоимость генерации</b>: 0 ₸ (автономный рендер узла)\n"
    "• <b>Тайминг</b>: 6 секунд (динамический zoom-in)\n\n"
    "<i>Готово к мгновенной публикации заказчиком.</i>"
)

with open(VIDEO_PATH, "rb") as f:
    video_bytes = f.read()

body = bytearray()
def add_field(name, value):
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode("utf-8"))

add_field("chat_id", str(ALLOWED_CHAT_ID))
add_field("caption", caption)
add_field("parse_mode", "HTML")

body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"promo_kostanay.mp4\"\r\nContent-Type: video/mp4\r\n\r\n".encode("utf-8"))
body.extend(video_bytes)
body.extend(f"\r\n--{boundary}--\r\n".encode("utf-8"))

req = urllib.request.Request(url, data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        print("[+] Видео успешно доставлено в Telegram.")
except Exception as e:
    print(f"[-] Ошибка отправки: {e}")
