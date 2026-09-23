"""
Скрипт: migrate_csv_to_sqlite.py
Каталог: ~/AntiVavilon/
Назначение: Перенос контактов из leads_tracker.csv в SQLite (leads.db).
"""

import csv
import os
import sqlite3

CSV_PATH = os.path.expanduser('~/AntiVavilon/leads_tracker.csv')
DB_PATH = os.path.expanduser('~/AntiVavilon/leads.db')


def migrate():
    if not os.path.exists(CSV_PATH):
        print(f"❌ Файл {CSV_PATH} не найден. Миграция невозможна.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Создание таблицы leads
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            telegram_nick TEXT UNIQUE NOT NULL,
            status TEXT NOT NULL DEFAULT 'new',
            last_action_at TEXT
        );
    """)

    # Индекс для ускорения фильтрации
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_leads_status_action 
        ON leads (status, last_action_at);
    """)

    migrated = 0
    skipped = 0

    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            company = row.get('Company', 'Компания').strip()
            raw_nick = row.get('Telegram_Nick', '').strip()
            status = row.get('Status', 'new').strip().lower()
            last_action = row.get('Last_Action_At', None)

            if not raw_nick or raw_nick.upper() == 'N/A':
                skipped += 1
                continue

            clean_nick = raw_nick.lstrip('@')

            try:
                cursor.execute("""
                    INSERT INTO leads (company, telegram_nick, status, last_action_at)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(telegram_nick) DO UPDATE SET
                        company = excluded.company,
                        status = excluded.status,
                        last_action_at = COALESCE(excluded.last_action_at, leads.last_action_at);
                """, (company, clean_nick, status, last_action))
                migrated += 1
            except Exception as err:
                print(f"⚠️ Ошибка строки {company} ({clean_nick}): {err}")

    conn.commit()
    conn.close()

    print("========================================")
    print("✅ МИГРАЦИЯ В SQLITE ЗАВЕРШЕНА")
    print(f"• Успешно перенесено: {migrated}")
    print(f"• Пропущено без ника: {skipped}")
    print(f"• Файл базы:         {DB_PATH}")
    print("========================================")


if __name__ == '__main__':
    migrate()
