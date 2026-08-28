#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A18 Systems — Background Watcher & Expiry Guardian
Защита от спам-петель, однократные уведомления, создание + ротация бэкапов.
"""

import os
import glob
import sqlite3
import json
import tarfile
import urllib.request
from datetime import datetime
from a18_security_patch import DB_PATH, BASE_DIR

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", os.getenv("TELEGRAM_CHAT_ID", ""))

def send_telegram_alert(chat_id, text: str):
    if not BOT_TOKEN or not chat_id:
        return
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"⚠️ Ошибка отправки TG alert: {e}")

def process_expirations():
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n🔍 [A23 Watcher] Запуск проверки подписок ({now_str})...")

    if not os.path.exists(DB_PATH):
        print("База данных не найдена.")
        return

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, user_id, expires_at, access_code
            FROM subscribers
            WHERE expires_at <= CURRENT_TIMESTAMP
              AND notified_expiry = 0
              AND is_archived = 0
        """)
        expired_users = cursor.fetchall()

        for sub_id, uid, exp, code in expired_users:
            msg_user = (
                "⚠️ <b>Срок действия вашей подписки A18 Systems истёк.</b>\n\n"
                "Для продления доступа получите новый код или напишите администратору."
            )
            send_telegram_alert(uid, msg_user)

            cursor.execute("""
                UPDATE subscribers
                SET notified_expiry = 1, notified_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (sub_id,))
            conn.commit()

            print(f" • [Уведомлен] User ID: {uid} (Срок: {exp})")

            if ADMIN_CHAT_ID:
                send_telegram_alert(
                    ADMIN_CHAT_ID,
                    f"ℹ️ <b>Подписка завершена:</b>\nUser: <code>{uid}</code>\nКод: <code>{code}</code>"
                )

        cursor.execute("""
            UPDATE subscribers
            SET is_archived = 1
            WHERE expires_at <= datetime('now', '-7 days')
              AND is_archived = 0
        """)
        archived_count = cursor.rowcount
        conn.commit()

        if archived_count > 0:
            print(f" 🗄 Заархивировано старых записей: {archived_count}")

def create_db_backup():
    if not os.path.exists(DB_PATH):
        return None

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = os.path.join(BASE_DIR, "backups")
    os.makedirs(backup_dir, exist_ok=True)
    backup_path = os.path.join(backup_dir, f"a18_backup_{ts}.tar.gz")

    with tarfile.open(backup_path, "w:gz") as tar:
        tar.add(DB_PATH, arcname=os.path.basename(DB_PATH))

    print(f" 💾 Создан бэкап: {os.path.basename(backup_path)}")
    return backup_path

def rotate_backups(max_keep: int = 5):
    backup_files = sorted(glob.glob(os.path.join(BASE_DIR, "backups/a18_backup_*.tar.gz")))
    if len(backup_files) > max_keep:
        to_remove = backup_files[:-max_keep]
        for f in to_remove:
            try:
                os.remove(f)
                print(f" 🗑 Ротация: удалён старый бэкап {os.path.basename(f)}")
            except Exception as e:
                print(f" Ошибка удаления {f}: {e}")

def main():
    process_expirations()
    create_db_backup()
    rotate_backups(5)
    print("✅ Цикл проверки Watcher завершён успешно.\n")

if __name__ == "__main__":
    main()
