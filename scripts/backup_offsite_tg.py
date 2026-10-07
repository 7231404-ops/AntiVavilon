#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import tarfile
from pathlib import Path
from datetime import datetime
import urllib.request
import urllib.parse
import mimetypes

BASE_DIR = Path.home() / "AntiVavilon"
ENV_FILE = BASE_DIR / ".control_channel.env"
BACKUP_DIR = BASE_DIR / "storage/backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

def get_env():
    token, chat_id = None, None
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'").strip()
                if k in ("SALES_BOT_TOKEN", "TELEGRAM_BOT_TOKEN", "BOT_TOKEN") and not token:
                    token = v
                elif k in ("CONTROL_CHAT_ID", "TELEGRAM_CHAT_ID", "CHAT_ID") and not chat_id:
                    chat_id = v
    return token, chat_id

def create_archive():
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = BACKUP_DIR / f"citadel_a18_backup_{ts}.tar.gz"
    
    files_to_save = [
        BASE_DIR / "tch20_v2/data/tch20_ledger.db",
        BASE_DIR / "evidence_report.json",
        BASE_DIR / ".control_channel.env"
    ]
    
    with tarfile.open(archive_name, "w:gz") as tar:
        for f in files_to_save:
            if f.exists():
                tar.add(f, arcname=f.name)
    
    return archive_name

def send_to_tg(file_path: Path):
    token, chat_id = get_env()
    if not token or not chat_id:
        print("[!] Не задан токен или chat_id", file=sys.stderr)
        return False
        
    url = f"https://api.telegram.org/bot{token}/sendDocument"
    boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"
    
    body = bytearray()
    # chat_id
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode())
    
    # caption
    caption = f"📦 <b>OFF-SITE BACKUP CITADEL A18</b>\n<i>Холодный слепок Казны и Реестра: {datetime.now().strftime('%d.%m.%Y %H:%M')}</i>"
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode())
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="parse_mode"\r\n\r\nHTML\r\n'.encode())
    
    # document
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(f'Content-Disposition: form-data; name="document"; filename="{file_path.name}"\r\n'.encode())
    body.extend(f"Content-Type: application/gzip\r\n\r\n".encode())
    body.extend(file_path.read_bytes())
    body.extend(f"\r\n--{boundary}--\r\n".encode())
    
    req = urllib.request.Request(url, data=bytes(body), headers={
        "Content-Type": f"multipart/form-data; boundary={boundary}"
    })
    
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print("[+] Холодный бэкап успешно отправлен в Telegram.")
            # Удаляем локальную копию после успешной передачи
            file_path.unlink(missing_ok=True)
            return True
    except Exception as e:
        print(f"[!] Сбой отправки бэкапа: {e}", file=sys.stderr)
        return False

if __name__ == "__main__":
    archive = create_archive()
    send_to_tg(archive)
