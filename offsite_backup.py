#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
offsite_backup.py
Ежедневный off-site бэкап АнтиВавилон в Telegram:
 - antivavilon_vault_<tag>.tar.gz  — критичные БД
 - antivavilon_code_<tag>.tar.gz   — исходники + конфиги
"""

import os
import tarfile
import datetime
import requests
import glob

BASE_DIR = "/data/data/com.termux/files/home/AntiVavilon"
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
os.makedirs(BACKUP_DIR, exist_ok=True)

DB_FILES = [
    "data/mustang_depot.db",
    "antivavilon.db",
    "a18_docflow.db",
    "omnipost.db",
]

CODE_ITEMS = [
    "modules", "scripts", "core", "runtime", "migrations",
    "web", "static", "docs", "config",
    ".env", ".control_channel.env",
]

CODE_EXCLUDE_PATTERNS = [
    "__pycache__", "/.git/", "node_modules", "/artifacts/",
    "/backups/", "/releases/", "/logs/", "/reports/", "/data/",
    "web_backup_", "boot_backup", "boot_archive",
]

CODE_EXCLUDE_EXTS = [".log", ".mp3", ".mp4", ".wav", ".pyc"]


def get_secret(key):
    env_path = os.path.join(BASE_DIR, ".env")
    with open(env_path, encoding="utf-8") as f:
        for line in f:
            if line.startswith(key + "="):
                return line.strip().split("=", 1)[1].strip("\"'")
    return ""


def _code_filter(tarinfo):
    name = tarinfo.name
    for pat in CODE_EXCLUDE_PATTERNS:
        if pat in name:
            return None
    for ext in CODE_EXCLUDE_EXTS:
        if name.endswith(ext):
            return None
    return tarinfo


def build_db_archive(tag):
    name = f"antivavilon_vault_{tag}.tar.gz"
    path = os.path.join(BACKUP_DIR, name)
    packed = []
    with tarfile.open(path, "w:gz") as tar:
        for f in DB_FILES:
            p = os.path.join(BASE_DIR, f)
            if os.path.exists(p):
                tar.add(p, arcname=os.path.basename(f))
                packed.append(os.path.basename(f))
    return path, name, packed


def build_code_archive(tag):
    name = f"antivavilon_code_{tag}.tar.gz"
    path = os.path.join(BACKUP_DIR, name)
    packed = []
    with tarfile.open(path, "w:gz") as tar:
        for item in CODE_ITEMS:
            p = os.path.join(BASE_DIR, item)
            if os.path.exists(p):
                tar.add(p, arcname=item, filter=_code_filter)
                packed.append(item)
        for pattern in ("*.py", "*.sh"):
            for f in glob.glob(os.path.join(BASE_DIR, pattern)):
                if os.path.isfile(f):
                    tar.add(f, arcname=os.path.basename(f), filter=_code_filter)
                    packed.append(os.path.basename(f))
    return path, name, packed


def send_document(token, chat_id, path, filename, caption, timeout=180):
    url = f"https://api.telegram.org/bot{token}/sendDocument"
    with open(path, "rb") as doc:
        r = requests.post(
            url,
            data={"chat_id": chat_id, "caption": caption},
            files={"document": (filename, doc)},
            timeout=timeout,
        )
    return r


def rotate(pattern_glob, keep=5):
    files = sorted(glob.glob(os.path.join(BACKUP_DIR, pattern_glob)))
    for old in files[:-keep]:
        try:
            os.remove(old)
            print(f"[*] Удалён старый: {os.path.basename(old)}")
        except Exception:
            pass


def run_offsite_backup():
    tag = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    token = get_secret("TELEGRAM_BOT_TOKEN")
    chat_id = "1853566764"

    if not token:
        print("[!] TELEGRAM_BOT_TOKEN не найден")
        return

    # --- Архив 1: БД ---
    db_path, db_name, db_packed = build_db_archive(tag)
    if db_packed:
        print(f"[DB] {db_path}")
        print(f"[DB] Файлы: {', '.join(db_packed)}")
        caption = f"🛡 Суверенный бэкап БД АнтиВавилон\nМетка: {tag}\nБазы: {', '.join(db_packed)}"
        r = send_document(token, chat_id, db_path, db_name, caption)
        if r.status_code == 200:
            print("[DB] ✅ Доставлен в Telegram")
        else:
            print(f"[DB] [!] Ошибка: {r.status_code} {r.text[:200]}")
    else:
        print("[DB] [!] Нет баз для бэкапа")

    # --- Архив 2: Код ---
    code_path, code_name, code_packed = build_code_archive(tag)
    if code_packed:
        print(f"[CODE] {code_path}")
        print(f"[CODE] Элементов: {len(code_packed)}")
        size_mb = os.path.getsize(code_path) / (1024 * 1024)
        print(f"[CODE] Размер: {size_mb:.1f} МБ")
        caption = f"📦 Бэкап исходников АнтиВавилон\nМетка: {tag}\nЭлементов: {len(code_packed)}"
        r = send_document(token, chat_id, code_path, code_name, caption)
        if r.status_code == 200:
            print("[CODE] ✅ Доставлен в Telegram")
        else:
            print(f"[CODE] [!] Ошибка: {r.status_code} {r.text[:200]}")
    else:
        print("[CODE] [!] Нечего паковать")

    # --- Ротация ---
    rotate("antivavilon_vault_*.tar.gz", keep=5)
    rotate("antivavilon_code_*.tar.gz", keep=5)


if __name__ == "__main__":
    run_offsite_backup()
