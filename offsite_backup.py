#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
offsite_backup.py
Ежедневный off-site бэкап критичных баз в Telegram.
"""

import os
import tarfile
import datetime
import requests
import glob

BASE_DIR = "/data/data/com.termux/files/home/AntiVavilon"
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
os.makedirs(BACKUP_DIR, exist_ok=True)

def get_secret(key):
    env_path = os.path.join(BASE_DIR, ".env")
    with open(env_path, encoding="utf-8") as f:
        for line in f:
            if line.startswith(key + "="):
                return line.strip().split("=", 1)[1].strip("\"'")
    return ""

def run_offsite_backup():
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

    if not packed:
        print("[!] Нет баз для бэкапа")
        return

    print(f"[*] Архив: {archive_path}")
    print(f"[*] Файлы: {', '.join(packed)}")

    token = get_secret("TELEGRAM_BOT_TOKEN")
    chat_id = "1853566764"  # рабочий chat_id

    if not token:
        print("[!] TELEGRAM_BOT_TOKEN не найден")
        return

    url = f"https://api.telegram.org/bot{token}/sendDocument"
    caption = f"🛡 Суверенный бэкап АнтиВавилон\nМетка: {tag}\nБазы: {', '.join(packed)}"

    with open(archive_path, "rb") as doc:
        r = requests.post(
            url,
            data={"chat_id": chat_id, "caption": caption},
            files={"document": (archive_name, doc)},
            timeout=90
        )
        if r.status_code == 200:
            print("✅ Бэкап успешно доставлен в Telegram")
        else:
            print(f"[!] Ошибка: {r.status_code} {r.text[:200]}")

    # Чистим старые vault-архивы (оставляем последние 5)
    vaults = sorted(glob.glob(os.path.join(BACKUP_DIR, "antivavilon_vault_*.tar.gz")))
    for old in vaults[:-5]:
        try:
            os.remove(old)
            print(f"[*] Удалён старый: {os.path.basename(old)}")
        except Exception:
            pass

if __name__ == "__main__":
    run_offsite_backup()
