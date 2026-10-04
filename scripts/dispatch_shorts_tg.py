#!/usr/bin/env python3
import os
import sys
import json
import urllib.request
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
sys.path.insert(0, str(BASE_DIR))

token = None
chat_id = None
try:
    import remote_bot
    token = getattr(remote_bot, "TOKEN", None) or getattr(remote_bot, "BOT_TOKEN", None)
    chat_id = getattr(remote_bot, "ADMIN_CHAT_ID", None) or getattr(remote_bot, "CHAT_ID", None)
except Exception:
    pass

if not chat_id:
    chat_file = BASE_DIR / "data" / "last_chat_id.txt"
    if chat_file.exists():
        chat_id = chat_file.read_text().strip()

def send_video_tg(video_path, caption):
    if not token or not chat_id:
        print(f"[ERR] Токен или Chat ID не найдены. Token: {bool(token)}, Chat: {bool(chat_id)}")
        return False

    url = f"https://api.telegram.org/bot{token}/sendVideo"
    boundary = "----WebKitFormBoundaryA18UnifiedBoundary"

    with open(video_path, "rb") as f:
        video_bytes = f.read()

    body = bytearray()
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode())
    
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode())
    
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="parse_mode"\r\n\r\nHTML\r\n'.encode())

    filename = Path(video_path).name
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="video"; filename="{filename}"\r\n'.encode())
    body.extend(b'Content-Type: video/mp4\r\n\r\n')
    body.extend(video_bytes)
    body.extend(f"\r\n--{boundary}--\r\n".encode())

    req = urllib.request.Request(url, data=bytes(body))
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")

    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            res_data = json.loads(resp.read().decode())
            if res_data.get("ok"):
                print(f"[OK] Видео успешно доставлено! Msg ID: {res_data['result']['message_id']}")
                return True
            else:
                print(f"[FAIL] Ответ API: {res_data}")
                return False
    except Exception as e:
        print(f"[EXC] Ошибка отправки: {e}")
        return False

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else str(BASE_DIR / "media" / "oscilloscope_shorts_0_plus_0_eq_1.mp4")
    caption = (
        "⚡ <b>РЕЗОНАНС ФОРМЫ И ЧАСТОТЫ // 0 + 0 = 1</b>\n\n"
        "• Несущая частота: 432 Hz\n"
        "• Осциллограмма: Торсионный резонанс\n"
        "• Узел: AntiVavilon Sovereign Gate"
    )
    if os.path.exists(target):
        send_video_tg(target, caption)
    else:
        print(f"[ERR] Файл {target} не найден.")
