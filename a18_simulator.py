# -*- coding: utf-8 -*-
import sqlite3
import sys
from datetime import datetime

DB_PATH = '/data/data/com.termux/files/home/AntiVavilon/data/mustang_depot.db'

def simulate_andon_alert(target_name, issue_type):
    print(f"[⏳] Инициирован триггер Andon для: {target_name}")
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE enterprises 
            SET status = ?, notes = ? 
            WHERE name = ?
        """, (f"🚨 КРИТИЧЕСКИЙ ПРОСТОЙ ({issue_type})", f"Сбой зафиксирован оператором: {datetime.now().strftime('%H:%M:%S')}", target_name))
        
        try:
            cursor.execute("INSERT INTO deals (amount, timestamp) VALUES (?, ?)", (-50000, datetime.now().isoformat()))
        except sqlite3.OperationalError:
            pass
        
        conn.commit()
        conn.close()
        print(f"[🟢 УСПЕХ] Матрица целей перестроена. Сигнал тревоги подан в контур.")
    except Exception as e:
        print(f"[🔴 ОШИБКА] Не удалось пробить периметр СУБД: {e}")

if __name__ == "__main__":
    # Если аргумент не передан, выводим подсказку
    if len(sys.argv) < 2:
        print("=== СИМУЛЯТОР АВАРИЙ ANDON v1.2 ===")
        print("Использование:")
        print("  python a18_simulator.py 1 -> Сбой на Костанайском Мелькомбинате")
        print("  python a18_simulator.py 2 -> Блокировка локомотива КТЖ (ЦУП)")
        sys.exit(0)
        
    choice = sys.argv[1]
    if choice == "1":
        simulate_andon_alert("ТОО Костанайский Мелькомбинат", "Задержка элеватора")
    elif choice == "2":
        simulate_andon_alert("АО КТЖ - Грузовые перевозки (ЦУП)", "Нет магистрального тепловоза")
    else:
        print("❌ Неверный сценарий. Используйте 1 или 2.")
