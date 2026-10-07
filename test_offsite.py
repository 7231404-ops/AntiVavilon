#!/usr/bin/env python3
import os, tarfile, datetime, requests

BASE_DIR = "/data/data/com.termux/files/home/AntiVavilon"
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
os.makedirs(BACKUP_DIR, exist_ok=True)

def get_secret(key):
    with open(os.path.join(BASE_DIR, ".env")) as f:
        for line in f:
            if line.startswith(key + "="):
                return line.strip().split("=", 1)[1].strip("\"'")
    return ""

tag = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
archive_name = f"antivavilon_vault_{tag}.tar.gz"
archive_path = os.path.join(BACKUP_DIR, archive_name)

files_to_pack = [
    "data/mustang_depot.db",
    "antivavilon.db",
    "a18_docflow.db",
    "omnipost.db",
]

packed = []
with tarfile.open(archive_path, "w:gz") as tar:
    for f in files_to_pack:
        p = os.path.join(BASE_DIR, f)
        if os.path.exists(p):
            tar.add(p, arcname=os.path.basename(f))
            packed.append(os.path.basename(f))

print("[*] Архив:", archive_path)
print("[*] Файлы:", ", ".join(packed))

token = get_secret("TELEGRAM_BOT_TOKEN")
chat_id = get_secret("TELEGRAM_CHAT_ID") or "1853566764"

print("[*] token len:", len(token))
print("[*] chat_id:", chat_id)

url = f"https://api.telegram.org/bot{token}/sendDocument"
caption = f"Суверенный бэкап АнтиВавилон\nМетка: {tag}\nБазы: {', '.join(packed)}"

with open(archive_path, "rb") as doc:
    r = requests.post(
        url,
        data={"chat_id": chat_id, "caption": caption},
        files={"document": (archive_name, doc)},
        timeout=60
    )
    print("Статус:", r.status_code)
    print(r.text[:400])
