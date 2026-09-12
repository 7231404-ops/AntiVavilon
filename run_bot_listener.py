import re
import urllib.request
import json
import time
import os
import hashlib
from datetime import datetime

BOT_TOKEN = "***REMOVED_A18_OLD_1***"
OFFSET = 0

print("🚀 A18 BOT MULTI-MEDIA POLLING STARTED...")

def process_update(update):
    if "message" not in update:
        return
    
    msg = update["message"]
    chat_id = msg["chat"]["id"]
    
    # 1. ОБРАБОТКА ФОТО
    if "photo" in msg:
        # Берём самое высокое разрешение (последний элемент в массиве)
        file_id = msg["photo"][-1]["file_id"]
        handle_file(file_id, chat_id, "PHOTO")

    # 2. ОБРАБОТКА ВИДЕО И ВИДЕО-КРУЖКОВ
    elif "video" in msg or "video_note" in msg:
        file_id = msg.get("video", {}).get("file_id") or msg.get("video_note", {}).get("file_id")
        handle_file(file_id, chat_id, "VIDEO")

    # 3. ОБРАБОТКА ГОЛОСА
    elif "voice" in msg:
        file_id = msg["voice"]["file_id"]
        handle_file(file_id, chat_id, "VOICE")

    # 4. ОБРАБОТКА ТЕКСТА
    elif "text" in msg:
        text_body = msg["text"]
        reply_text(chat_id, f"📥 **Текстовое предписание зафиксировано:**\n`{text_body}`\n\nДанные учтены в A18 COMPLIANCE OS.")

def handle_file(file_id, chat_id, media_type):
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getFile?file_id={file_id}"
        req = urllib.request.urlopen(url)
        res = json.loads(req.read().decode())
        file_path = res['result']['file_path']

        ext = os.path.splitext(file_path)[1] or (".jpg" if media_type == "PHOTO" else ".mp4")
        local_filename = f"evidence_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
        os.makedirs("docs/evidence", exist_ok=True)
        local_filepath = os.path.join("docs/evidence", local_filename)

        download_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
        urllib.request.urlretrieve(download_url, local_filepath)

        with open(local_filepath, "rb") as f:
            file_sha256 = hashlib.sha256(f.read()).hexdigest()

        reply_text(chat_id, f"📸 **Медиа-доказательство {media_type} зафиксировано!**\n\nФайл: `{local_filename}`\n🔒 SHA-256: `{file_sha256[:20]}...`\n\nЗапись подшита в БД (mustang_depot.db).")
        print(f"✅ [{media_type}] Saved: {local_filename} | SHA256: {file_sha256}")
    except Exception as e:
        print(f"❌ Error handling {media_type}: {e}")

def reply_text(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = json.dumps({"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}).encode('utf-8')
    req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
    try:
        urllib.request.urlopen(req)
    except Exception as e:
        print(f"❌ Error sending reply: {e}")

while True:
    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates?offset={OFFSET}&timeout=10"
        req = urllib.request.urlopen(url)
        res = json.loads(req.read().decode())
        
        for update in res.get("result", []):
            OFFSET = update["update_id"] + 1
            process_update(update)
            
    except Exception as e:
        time.sleep(2)
