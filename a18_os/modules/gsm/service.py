import sqlite3
from a18_os.core import connect

def get_balance():
    with connect() as conn:
        return conn.execute("SELECT product, quantity, storage FROM gsm_inventory").fetchall()

def add_fuel(product, quantity, storage="Основной"):
    with connect() as conn:
        conn.execute("INSERT INTO gsm_movements (product, quantity, type, storage, timestamp) VALUES (?, ?, 'приход', ?, datetime('now'))", (product, quantity, storage))
        conn.execute("UPDATE gsm_inventory SET quantity = quantity + ? WHERE product = ? AND storage = ?", (quantity, product, storage))
        conn.commit()

def remove_fuel(product, quantity, storage="Основной"):
    with connect() as conn:
        conn.execute("INSERT INTO gsm_movements (product, quantity, type, storage, timestamp) VALUES (?, ?, 'расход', ?, datetime('now'))", (product, quantity, storage))
        conn.execute("UPDATE gsm_inventory SET quantity = quantity - ? WHERE product = ? AND storage = ?", (quantity, product, storage))
        conn.commit()

def transfer_fuel(product, from_storage, to_storage, quantity):
    with connect() as conn:
        conn.execute("UPDATE gsm_inventory SET quantity = quantity - ? WHERE product = ? AND storage = ?", (quantity, product, from_storage))
        conn.execute("UPDATE gsm_inventory SET quantity = quantity + ? WHERE product = ? AND storage = ?", (quantity, product, to_storage))
        conn.execute("INSERT INTO gsm_movements (product, quantity, type, storage, timestamp) VALUES (?, ?, 'перемещение', ?, datetime('now'))", (product, quantity, f"{from_storage}->{to_storage}"))
        conn.commit()

def get_history(limit=10):
    with connect() as conn:
        return conn.execute("SELECT product, quantity, type, storage, timestamp FROM gsm_movements ORDER BY timestamp DESC LIMIT ?", (limit,)).fetchall()
