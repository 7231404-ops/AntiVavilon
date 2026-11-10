#!/usr/bin/env python3
import os
import json
import glob
import urllib.request

WORK_DIR = os.path.expanduser("~/AntiVavilon/media_pipeline/inspect_temp")
MANIFEST_FILE = os.path.join(WORK_DIR, "inspect_manifest.json")
TOKEN_FILE = os.path.expanduser("~/AntiVavilon/data/bot_token.txt")
CHAT_ID = "1853566764"

if not os.path.exists(MANIFEST_FILE):
    print("❌ Манифест не найден. Сначала выполните media_inspector.py")
    exit(1)

with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
    manifest = json.load(f)

with open(TOKEN_FILE, "r", encoding="utf-8") as f:
    token = f.read().strip()

frames = sorted(glob.glob(os.path.join(WORK_DIR, "frame_*.jpg")))

print(f"📡 Передача анализа файла {manifest['source']} в Telegram...")

caption = (
    f"👁 <b>CITADEL A18 // АНАЛИЗ МЕДИА-КОНТУРА</b>\n"
    f"━━━━━━━━━━━━━━━━━━━━\n"
    f"📁 <b>Источник:</b> <code>{manifest['source']}</code>\n"
    f"🎞 <b>Ключевых кадров:</b> {manifest['frames_count']}\n"
    f"🎙 <b>Аудиоканал:</b> {'Извлечен (16 kHz mono)' if manifest['audio_extracted'] else 'Отсутствует'}\n"
    f"⚙️ <b>Статус:</b> СИНТЕЗ ЗАВЕРШЕН (ШТАТНО)\n"
    f"━━━━━━━━━━━━━━━━━━━━\n"
    f"<i>Автономный инспектор Termux | Костанай</i>"
)

# 1. Отправка текстовой сводки
msg_url = f"https://api.telegram.org/bot{token}/sendMessage"
msg_payload = {"chat_id": CHAT_ID, "text": caption, "parse_mode": "HTML"}
req_msg = urllib.request.Request(
    msg_url,
    data=json.dumps(msg_payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)
try:
    with urllib.request.urlopen(req_msg, timeout=10) as resp:
        print("✅ Текстовая сводка доставлена")
except Exception as e:
    print(f"❌ Ошибка отправки сводки: {e}")

# 2. Отправка контрольного первого кадра
if frames:
    first_frame = frames[0]
    boundary = "----WebKitFormBoundaryA18Inspect"
    body = bytearray()
    
    def add_f(k, v):
        body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())

    add_f("chat_id", CHAT_ID)
    add_f("caption", f"🖼 Контрольный срез: {os.path.basename(first_frame)}")
    
    body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"frame.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n".encode())
    with open(first_frame, "rb") as f:
        body.extend(f.read())
    body.extend(f"\r\n--{boundary}--\r\n".encode())

    req_photo = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendPhoto",
        data=bytes(body),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    try:
        with urllib.request.urlopen(req_photo, timeout=20) as resp:
            print("✅ Контрольный кадр доставлен в канал")
    except Exception as e:
        print(f"❌ Ошибка отправки кадра: {e}")

print("🏁 Цикл мультимодальной инспекции полностью завершен.")
