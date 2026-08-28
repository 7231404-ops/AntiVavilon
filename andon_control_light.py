# -*- coding: utf-8 -*-
import sqlite3
import sys

DB_PATH = 'andon_civilian.db'

def change_status(sector_id, new_status, hazard):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("UPDATE sectors SET status = ?, hazard_level = ? WHERE id = ?", (new_status, hazard, sector_id))
    conn.commit()
    
    cursor.execute("SELECT name, status FROM sectors WHERE id = ?", (sector_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        print(f"\n🚨 [ИЗМЕНЕНИЕ МАТРИЦЫ] {row[0]} -> Новый статус: {row[1]}")

def show_matrix():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, status, hazard_level FROM sectors")
    rows = cursor.fetchall()
    conn.close()
    
    print("\n=== ТЕКУЩЕЕ СОСТОЯНИЕ ГРАЖДАНСКОГО КОНТУРА ===")
    for row in rows:
        icon = "🟢" if row[3] == 0 else "🔴"
        print(f"{icon} ID {row[0]}: {row[1]} | Статус: {row[2]}")
    print("==============================================")

if __name__ == "__main__":
    if len(sys.argv) > 2:
        # Пример: python andon_control_light.py 1 "АВАРИЯ" 1
        change_status(int(sys.argv[1]), sys.argv[2], int(sys.argv[3]))
    else:
        show_matrix()
