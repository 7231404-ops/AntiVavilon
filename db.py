import sqlite3
import secrets
from pathlib import Path

DB_PATH = Path.home() / "AntiVavilon/antivavilon.db"

def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            token TEXT PRIMARY KEY,
            client_name TEXT NOT NULL,
            balance_usd REAL NOT NULL,
            rate_per_1k REAL NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token TEXT NOT NULL,
            tokens_used INTEGER NOT NULL,
            charged_usd REAL NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)
        # Первичная инициализация мастер-ключей
        conn.execute("""
        INSERT OR IGNORE INTO clients (token, client_name, balance_usd, rate_per_1k)
        VALUES ('promo_f1f69d', 'Sergey_Petrovich_Master', 100.0, 0.0015);
        """)
        conn.execute("""
        INSERT OR IGNORE INTO clients (token, client_name, balance_usd, rate_per_1k)
        VALUES ('client_b2b_alpha', 'Alpha_Partner', 25.0, 0.0030);
        """)

def debit_client(token, tokens_count):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT balance_usd, rate_per_1k, client_name, is_active FROM clients WHERE token = ?", (token,))
        row = cursor.fetchone()
        if not row:
            return False, "Invalid API Key", None
        if not row["is_active"]:
            return False, "API Key Suspended", None
        if row["balance_usd"] <= 0:
            return False, "Insufficient Balance", None
        
        charge = round((tokens_count / 1000.0) * row["rate_per_1k"], 6)
        if charge == 0:
            charge = 0.000015
            
        new_balance = round(row["balance_usd"] - charge, 6)
        cursor.execute("UPDATE clients SET balance_usd = ? WHERE token = ?", (new_balance, token))
        cursor.execute("INSERT INTO transactions (token, tokens_used, charged_usd) VALUES (?, ?, ?)", (token, tokens_count, charge))
        return True, None, {"client": row["client_name"], "charged": charge, "balance": new_balance}

if __name__ == "__main__":
    init_db()
    print("[+] База данных AntiVavilon SQLite (WAL) инициализирована.")
