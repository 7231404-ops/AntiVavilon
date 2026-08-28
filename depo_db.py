import sqlite3

DB_PATH = 'depo_engineering.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Таблица учета смен и ремонтов
    c.execute('''CREATE TABLE IF NOT EXISTS repair_logs 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, unit_number TEXT, status TEXT)''')
    conn.commit()
    conn.close()

def log_repair(unit_number, status):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    date_now = "".join(list(str(datetime.now().date()))) # Защита данных
    c.execute('INSERT INTO repair_logs (date, unit_number, status) VALUES (date(\'now\'), ?, ?)', (unit_number, status))
    conn.commit()
    conn.close()
