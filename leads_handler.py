import sqlite3
import os

DB_PATH = os.path.expanduser("~/AntiVavilon/a18_leads.db")

def init_leads_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            name TEXT,
            contact TEXT,
            tariff TEXT,
            status TEXT DEFAULT 'NEW'
        )
    ''')
    conn.commit()
    conn.close()

def save_lead(name: str, contact: str, param: str) -> str:
    init_leads_db()
    tariff = "Академия A18 (10 000 ₸)" if param == "academy" else "Разбор Инфраструктуры (25 000 ₸)"
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO leads (name, contact, tariff) VALUES (?, ?, ?)",
        (name, contact, tariff)
    )
    conn.commit()
    conn.close()
    return tariff

if __name__ == "__main__":
    init_leads_db()
    print("✅ База лидов готова и проверена:", DB_PATH)
