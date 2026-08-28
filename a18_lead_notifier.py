# -*- coding: utf-8 -*-
import fcntl
import os
import sqlite3
from pathlib import Path

import telebot

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "mustang_depot.db"
LOCK_PATH = ROOT / "storage" / "a18_lead_notifier.lock"

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()


def connect():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn


def build_message(row):
    lead_id, organization, name, contact, product, message = row

    return (
        f"🌐 НОВАЯ ЗАЯВКА A18 #{lead_id}\n"
        f"Организация: {organization}\n"
        f"Контактное лицо: {name}\n"
        f"Связь: {contact}\n"
        f"Направление: {product}\n"
        f"Задача: {message[:600]}"
    )


def main():
    if not BOT_TOKEN or not CHAT_ID:
        raise SystemExit("❌ Telegram-настройки отсутствуют")

    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)

    with LOCK_PATH.open("w") as lock_file:
        try:
            fcntl.flock(
                lock_file.fileno(),
                fcntl.LOCK_EX | fcntl.LOCK_NB,
            )
        except BlockingIOError:
            print("ℹ️ Повторитель уже работает")
            return

        with connect() as conn:
            conn.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_web_leads_notification
                ON web_leads(notified_at, id)
            """)

            rows = conn.execute("""
                SELECT id, organization, contact_name,
                       contact, product, message
                FROM web_leads
                WHERE notified_at IS NULL
                ORDER BY id
                LIMIT 20
            """).fetchall()

        if not rows:
            print("✅ Очередь уведомлений пуста")
            return

        bot = telebot.TeleBot(BOT_TOKEN)
        delivered = 0
        failed = 0

        for row in rows:
            lead_id = row[0]

            try:
                sent = bot.send_message(
                    CHAT_ID,
                    build_message(row),
                )
            except Exception as error:
                failed += 1

                with connect() as conn:
                    conn.execute("""
                        UPDATE web_leads
                        SET notify_attempts = notify_attempts + 1,
                            last_notify_error = ?
                        WHERE id = ?
                          AND notified_at IS NULL
                    """, (type(error).__name__, lead_id))
                    conn.commit()

                print(
                    f"⚠️ Заявка #{lead_id}: "
                    f"{type(error).__name__}"
                )
                continue

            with connect() as conn:
                conn.execute("""
                    UPDATE web_leads
                    SET notified_at = strftime(
                            '%Y-%m-%dT%H:%M:%SZ',
                            'now'
                        ),
                        notify_attempts = notify_attempts + 1,
                        telegram_message_id = ?,
                        last_notify_error = NULL
                    WHERE id = ?
                      AND notified_at IS NULL
                """, (sent.message_id, lead_id))
                conn.commit()

            delivered += 1
            print(f"✅ Заявка #{lead_id} доставлена")

        print(
            f"Итог: доставлено={delivered}, "
            f"ошибок={failed}"
        )


if __name__ == "__main__":
    main()
