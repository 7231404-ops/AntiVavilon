#!/usr/bin/env python3
import sqlite3
import os
import re

DB_PATH = os.path.expanduser("~/AntiVavilon/a18_leads.db")

def run_audit():
    if not os.path.exists(DB_PATH):
        print("❌ База данных не найдена.")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, created_at, name, contact, tariff, seal FROM leads ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()

    total_leads = len(rows)
    total_revenue = 0

    print("==================================================")
    print("📊 ИСПБ-ОТЧЕТ ПО БАЗЕ ДАННЫХ A18 OS")
    print("==================================================")
    
    for r in rows:
        lead_id, created_at, name, contact, tariff, seal = r
        
        # Точное извлечение суммы до символа ₸
        match = re.search(r'(\d[\d\s]*)\s*₸', tariff)
        if match:
            amount = int(match.group(1).replace(' ', ''))
        else:
            amount = 0
            
        total_revenue += amount

        print(f"• ID #{lead_id:02d} | {created_at} | {name} ({contact})")
        print(f"  Тариф: {tariff}")
        print(f"  Печать (0+0=1): {seal or 'Н/Д'}")
        print("--------------------------------------------------")

    print(f"📦 Всего зафиксировано лидов: {total_leads}")
    print(f"💰 Точный потенциал монетизации: {total_revenue:,} ₸".replace(',', ' '))
    print("==================================================")

if __name__ == "__main__":
    run_audit()
