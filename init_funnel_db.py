import sqlite3
import os

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DB_A18 = os.path.join(BASE_DIR, "a18.db")
DB_FIN = os.path.join(BASE_DIR, "finance.db")

# Таблица пользователей с источниками трафика
with sqlite3.connect(DB_A18) as conn:
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            source TEXT DEFAULT 'direct',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()

# Таблица финансовых заказов
with sqlite3.connect(DB_FIN) as conn:
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount REAL,
            currency TEXT DEFAULT 'KZT',
            service_name TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            paid_at TIMESTAMP
        )
    ''')
    conn.commit()

print("✅ Таблицы a18.db и finance.db успешно синхронизированы.")
