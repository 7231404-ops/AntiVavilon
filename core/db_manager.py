import sqlite3, os
from datetime import datetime
DB_PATH = "data/a18_enterprise.db"

def init_db():
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS gsm_inventory (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE, fuel_type TEXT, liters REAL, updated_at TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS cash_accounts (id INTEGER PRIMARY KEY AUTOINCREMENT, account_name TEXT UNIQUE, balance REAL, income_today REAL, updated_at TEXT)")
    cur.execute("INSERT OR IGNORE INTO gsm_inventory (name, fuel_type, liters, updated_at) VALUES ('Склад ГСМ №1', 'ДТ (Летнее)', 42500, datetime('now'))")
    cur.execute("INSERT OR IGNORE INTO gsm_inventory (name, fuel_type, liters, updated_at) VALUES ('Склад ГСМ №2', 'АИ-92', 18200, datetime('now'))")
    cur.execute("INSERT OR IGNORE INTO gsm_inventory (name, fuel_type, liters, updated_at) VALUES ('Депо ТЧ-20 Костанай', 'ДТ (Зимнее)', 85000, datetime('now'))")
    cur.execute("INSERT OR IGNORE INTO cash_accounts (account_name, balance, income_today, updated_at) VALUES ('Kaspi Pay B2B', 1485000, 250000, datetime('now'))")
    cur.execute("INSERT OR IGNORE INTO cash_accounts (account_name, balance, income_today, updated_at) VALUES ('Halyk Bank', 890000, 0, datetime('now'))")
    conn.commit()
    conn.close()

def get_gsm_summary():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT name, fuel_type, liters FROM gsm_inventory")
    rows = cur.fetchall()
    conn.close()
    total = sum(r[2] for r in rows)
    lines = ["⛽ <b>УЧЁТ ГСМ // КОСТАНАЙ (SQLITE)</b>", "==========================="]
    for r in rows:
        lines.append(f"📍 <b>{r[0]}:</b> {r[2]:,.0f} л <i>({r[1]})</i>")
    lines.append("===========================")
    lines.append(f"📦 <b>Суммарный запас:</b> <b>{total:,.0f} литров</b>")
    return "\n".join(lines)

def get_cash_summary():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT account_name, balance, income_today FROM cash_accounts")
    rows = cur.fetchall()
    conn.close()
    total = sum(r[1] for r in rows)
    now = datetime.now().strftime("%d.%m.%Y %H:%M")
    lines = ["💰 <b>КАССА И БАЛАНСЫ // KASPI PAY</b>", "===========================", f"🕒 <i>{now}</i>"]
    for r in rows:
        lines.append(f"💳 <b>{r[0]}:</b> {r[1]:,.0f} ₸ (Приход: +{r[2]:,.0f} ₸)")
    lines.append("===========================")
    lines.append(f"💵 <b>ИТОГО ЛИКВИДНОСТЬ:</b> <b>{total:,.0f} ₸</b>")
    return "\n".join(lines)
