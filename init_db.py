import sqlite3

def init_db():
    conn = sqlite3.connect('a18_leads.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            name TEXT NOT NULL,
            phone_or_username TEXT NOT NULL,
            tariff TEXT NOT NULL,
            status TEXT DEFAULT 'NEW'
        )
    ''')
    conn.commit()
    conn.close()
    print("✅ База данных a18_leads.db готова")

if __name__ == "__main__":
    init_db()
