#!/usr/bin/env python3
# Модуль КТЖ (исправленная версия)

import sqlite3
import csv
import json
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "mustang_depot.db"


try:
    from fuel_analyzer import save_report_to_db, get_db_connection
    from fuel_console import connect, require_positive, add_movement
    from fuel_write_bridge import _clean, _liters
except ImportError as e:
    print(f"⚠️ Не удалось импортировать топливные модули: {e}")
    print("   Будем использовать встроенные функции.")

def init_ktj_tables():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS travel_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            locomotive TEXT NOT NULL,
            route TEXT NOT NULL,
            departure_time TEXT,
            return_time TEXT,
            norm_liters REAL NOT NULL,
            fact_liters REAL NOT NULL,
            note TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS fuel_writeoffs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            locomotive TEXT NOT NULL,
            norm_liters REAL NOT NULL,
            fact_liters REAL NOT NULL,
            deviation REAL,
            reason TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
    print("✅ Таблицы КТЖ созданы/проверены.")

def add_travel_order(date, locomotive, route, dep_time, ret_time, norm, fact, note=""):
    if norm < 0 or fact < 0:
        raise ValueError("Расход не может быть отрицательным")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO travel_orders
        (date, locomotive, route, departure_time, return_time, norm_liters, fact_liters, note)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (date, locomotive, route, dep_time, ret_time, float(norm), float(fact), note))
    conn.commit()
    conn.close()
    return c.lastrowid

def add_fuel_writeoff(date, locomotive, norm, fact, reason=""):
    deviation = float(fact) - float(norm)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO fuel_writeoffs
        (date, locomotive, norm_liters, fact_liters, deviation, reason)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (date, locomotive, float(norm), float(fact), deviation, reason))
    conn.commit()
    conn.close()
    return c.lastrowid

def get_ktj_report(start_date=None, end_date=None):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    query = "SELECT norm_liters, fact_liters FROM travel_orders"
    params = []
    if start_date and end_date:
        query += " WHERE date BETWEEN ? AND ?"
        params = [start_date, end_date]
    c.execute(query, params)
    rows = c.fetchall()
    conn.close()
    if not rows:
        return "Нет данных за указанный период."
    total_norm = sum(float(row[0]) for row in rows)
    total_fact = sum(float(row[1]) for row in rows)
    diff = total_fact - total_norm
    pct = (diff / total_norm * 100) if total_norm else 0
    report = [
        f"Отчёт КТЖ за период: {start_date or 'все'} – {end_date or 'все'}",
        f"Количество путевых листов: {len(rows)}",
        f"Суммарный расход по норме: {total_norm:.2f} л",
        f"Суммарный фактический расход: {total_fact:.2f} л",
        f"Отклонение: {diff:+.2f} л ({pct:+.1f}%)",
        "Статус: " + ("✅ Экономия" if diff < 0 else "⚠️ Перерасход" if diff > 0 else "✅ В норме")
    ]
    return "\n".join(report)

def import_csv_to_travel_orders(csv_path):
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter=';')
        count = 0
        for row in reader:
            add_travel_order(
                row['Дата'],
                row['Локомотив'],
                row['Маршрут'],
                row.get('Время_выезда', ''),
                row.get('Время_возврата', ''),
                float(row['Расход_план']),
                float(row['Расход_факт']),
                row.get('Примечания', '')
            )
            count += 1
        print(f"✅ Импортировано {count} путевых листов из {csv_path}")

if __name__ == "__main__":
    init_ktj_tables()
    print("Модуль КТЖ готов.")
    add_travel_order("2026-08-01", "Л-101", "Костанай-Тобол", "08:00", "12:00", 150, 142, "тест")
    print("Тестовая запись добавлена.")
