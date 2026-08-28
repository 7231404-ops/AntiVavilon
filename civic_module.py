# -*- coding: utf-8 -*-
import sqlite3
import sys

DB_PATH = '/data/data/com.termux/files/home/AntiVavilon/data/mustang_depot.db'

def civic_report():
    """Адаптированный отчет для ОСИ / Малого бизнеса"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    print("--- [CIVILIAN MODE] ОТЧЕТ ПО ОБЪЕКТАМ ---")
    cursor.execute("SELECT name, status FROM enterprises LIMIT 5")
    for row in cursor.fetchall():
        print(f"Объект: {row[0]} | Статус: {row[1]}")
    conn.close()

def log_incident(target, description):
    """Быстрая фиксация бытовой проблемы"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE enterprises SET status = ?, notes = ? WHERE name = ?", 
                  (f"🚨 АВАРИЯ: {description}", "Приоритет: Гражданский", target))
    conn.commit()
    conn.close()
    print(f"[✅] Событие в гражданском контуре зафиксировано для: {target}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        civic_report()
    else:
        # Пример: python civic_module.py "Корпорация Сайман" "Протечка трубы"
        log_incident(sys.argv[1], sys.argv[2])
