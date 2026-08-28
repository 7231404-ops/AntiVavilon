import sqlite3

DB_PATH = 'mustang_depot.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS deals 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, client TEXT, amount INTEGER)''')
    conn.commit()
    conn.close()

def get_audit_data():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT COUNT(*), SUM(amount) FROM deals')
    count, total = c.fetchone()
    conn.close()
    return count, (total if total else 0)

def add_deal(client, amount):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO deals (client, amount) VALUES (?, ?)', (client, amount))
    conn.commit()
    conn.close()

def optimize_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('VACUUM')
    conn.commit()
    conn.close()
