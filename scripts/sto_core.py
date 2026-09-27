#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
МОДУЛЬ СТО ТЧ-20 КОСТАНАЙ
Автономный учет заказ-нарядов, расчет сметы и проведение в казну
"""
import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path.home() / "AntiVavilon" / "orders.db"
CASH_PATH = Path.home() / "AntiVavilon" / "cash.json"

SERVICES = {
    "1": ("Компьютерная диагностика ЭБУ", 8000),
    "2": ("Замена масла и фильтров ТЧ-20", 5000),
    "3": ("Ремонт ходовой части / подвески", 25000),
    "4": ("Капитальный осмотр / Дефектовка", 12000),
    "5": ("Шиномонтаж и балансировка R15-R18", 9000),
}

def init_sto_db():
    conn = sqlite3.connect(DB_PATH, timeout=15.0)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sto_orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_num TEXT UNIQUE,
        client_phone TEXT,
        car_model TEXT,
        service_title TEXT,
        amount REAL,
        status TEXT,
        created_at TEXT
    )
    """)
    conn.commit()
    conn.close()

def create_order(phone, car, service_key):
    init_sto_db()
    if service_key not in SERVICES:
        print("[!] Ошибка: Неверный код услуги.")
        return None
    
    title, price = SERVICES[service_key]
    order_num = f"STO-{datetime.now().strftime('%y%m%d-%H%M')}"
    
    conn = sqlite3.connect(DB_PATH, timeout=15.0)
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO sto_orders (order_num, client_phone, car_model, service_title, amount, status, created_at)
    VALUES (?, ?, ?, ?, ?, 'ACCEPTED', ?)
    """, (order_num, phone, car, title, price, datetime.now().isoformat()))
    
    # Репликация в кассовый контур
    cur.execute("""
    INSERT OR IGNORE INTO orders (order_ref, amount, status, created_at)
    VALUES (?, ?, 'SETTLED', ?)
    """, (order_num, price, datetime.now().isoformat()))
    
    conn.commit()
    conn.close()
    
    print(f"=== ЗАКАЗ-НАРЯД {order_num} СФОРМИРОВАН ===")
    print(f"Клиент:  {phone} | Авто: {car}")
    print(f"Услуга:  {title}")
    print(f"Сумма:   {price:,.2f} KZT [ПРОВЕДЕНО В КАССУ]")
    return order_num

if __name__ == "__main__":
    init_sto_db()
    print("[+] Модуль СТО ТЧ-20 инициализирован и готов к приему клиентов.")
