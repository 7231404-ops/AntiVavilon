# -*- coding: utf-8 -*-
import sqlite3
import time
from datetime import datetime

DB_PATH = '/data/data/com.termux/files/home/AntiVavilon/data/mustang_depot.db'

def simulate_andon_alert(target_name, issue_type):
    print(f"[⏳] Инициирован триггер Andon для: {target_name}")
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Обновляем статус объекта на КРИТИЧЕСКИЙ ПРОСТОЙ
        cursor.execute("""
            UPDATE enterprises 
            SET status = ?, notes = ? 
            WHERE name = ?
        """, (f"🚨 КРИТИЧЕСКИЙ ПРОСТОЙ ({issue_type})", f"Сбой зафиксирован оператором: {datetime.now().strftime('%H:%M:%S')}", target_name))
        
        # Записываем инцидент в таблицу сделок/актов как потенциальный убыток для аудита
        cursor.execute("""
            INSERT INTO deals (title, amount, timestamp) 
            VALUES (?, ?, ?)
        """, (f"Штраф/Простой: {target_name}", -50000, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        print(f"[🟢 УСПЕХ] Матрица целей перестроена. Сигнал тревоги подан в контур.")
    except Exception as e:
        print(f"[🔴 ОШИБКА] Не удалось пробить периметр СУБД: {e}")

if __name__ == "__main__":
    print("=== СИМУЛЯТОР АВАРИЙ ANDON v1.0 ===")
    print("1. Смоделировать задержку погрузки на Костанайском Мелькомбинате")
    print("2. Смоделировать блокировку локомотива КТЖ (ЦУП Астана)")
    choice = input("Выберите сценарий (1 или 2): ")
    
    if choice == "1":
        simulate_andon_alert("ТОО Костанайский Мелькомбинат", "Задержка элеватора")
    elif choice == "2":
        simulate_andon_alert("АО КТЖ - Грузовые перевозки (ЦУП)", "Нет магистрального тепловоза")
    else:
        print("Отмена операции.")
