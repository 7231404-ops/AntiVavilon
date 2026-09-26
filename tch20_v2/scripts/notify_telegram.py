#!/usr/bin/env python3
"""
Telegram Notification Dispatcher for TCH-20 (v2) Treasury Clearing.
Sends clearing alerts and attaches legally binding signed acts.
"""
import sys
import os
import json
import urllib.request
import urllib.parse
from pathlib import Path

def get_tg_credentials():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    
    parent_dir = Path(__file__).resolve().parent.parent.parent

    # 1. Считывание токена из .env
    env_file = parent_dir / ".env"
    if not token and env_file.is_file():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                token = line.split("=", 1)[1].strip().strip('"').strip("'")
                break

    # Резервный хардкод токена контура при отсутствии в env
    if not token:
        token = "***REMOVED_A18_OLD_3***"

    # 2. Считывание Chat ID из telegram_chat_ids.txt
    chats_file = parent_dir / "telegram_chat_ids.txt"
    if not chat_id and chats_file.is_file():
        for line in chats_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                chat_id = line
                break

    if not chat_id:
        chat_id = "1853566764"

    return token, chat_id

def send_message(token: str, chat_id: str, text: str):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps({
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read()

def send_document(token: str, chat_id: str, file_path: Path, caption: str = ""):
    url = f"https://api.telegram.org/bot{token}/sendDocument"
    boundary = "----WebKitFormBoundaryTCH20Clearing"
    file_bytes = file_path.read_bytes()
    filename = file_path.name
    
    body = bytearray()
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(f'Content-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode("utf-8"))
    
    if caption:
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(f'Content-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode("utf-8"))
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend('Content-Disposition: form-data; name="parse_mode"\r\n\r\nHTML\r\n'.encode("utf-8"))
        
    body.extend(f"--{boundary}\r\n".encode("utf-8"))
    body.extend(f'Content-Disposition: form-data; name="document"; filename="{filename}"\r\n'.encode("utf-8"))
    body.extend(b"Content-Type: text/plain\r\n\r\n")
    body.extend(file_bytes)
    body.extend(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    
    req = urllib.request.Request(
        url,
        data=bytes(body),
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()

def main():
    if len(sys.argv) < 2:
        print("Использование: python3 notify_telegram.py <текст> [файл_акта]")
        sys.exit(1)
        
    text = sys.argv[1]
    doc_path = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    
    token, chat_id = get_tg_credentials()
    try:
        if doc_path and doc_path.is_file():
            send_document(token, chat_id, doc_path, caption=text)
            print(f"[OK] Акт {doc_path.name} и отчет доставлены в Telegram.")
        else:
            send_message(token, chat_id, text)
            print("[OK] Сообщение доставлено в Telegram.")
    except Exception as exc:
        print(f"[ERROR] Ошибка Telegram API: {exc}", file=sys.stderr)

if __name__ == "__main__":
    main()
