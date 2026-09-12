import re
# -*- coding: utf-8 -*-
import sqlite3
import time
from datetime import datetime

DB_PATH = 'andon_civilian.db'

def process_bot_signal(sector_id, event_type):
    """
    Логика цифрового рабочего: принимает сигнал и меняет состояние матрицы.
    event_type: 'ALARM' (сбой) или 'OK' (ликвидация)
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT name, status, hazard_level FROM sectors WHERE id = ?", (sector_id,))
    row = cursor.fetchone()
    
    if not row:
        print(f"[🤖 БОТ] Ошибка: Сектор {sector_id} не найден.")
        conn.close()
        return

    now = datetime.now().strftime('%H:%M:%S')
    
    if event_type == 'ALARM':
        new_status = f"🚨 СБОЙ ЗАФИКСИРОВАН БОТОМ в {now}"
        cursor.execute("UPDATE sectors SET status = ?, hazard_level = 1 WHERE id = ?", (new_status, sector_id))
        print(f"[🤖 БОТ] Перехватил сигнал АВАРИИ на объекте [{row[0]}]. Матрица перестроена в состояние 1.")
    
    elif event_type == 'OK':
        cursor.execute("UPDATE sectors SET status = 'В ЛАДУ', hazard_level = 0 WHERE id = ?", (sector_id,))
        print(f"[🤖 БОТ] Перехватил сигнал ИСПРАВЛЕНИЯ на объекте [{row[0]}]. Время фиксации лада: {now}.")
        
    conn.commit()
    conn.close()

if __name__ == "__main__":
    print("==================================================")
    print("      АКАДЕМИЯ А18 | МОДУЛЬ II: ЖИВОЙ БОТ-РАБОЧИЙ  ")
    print("==================================================")
    
    # Симулируем реальную работу: бот получает сигнал о сбое на Пекарне (ID 3)
    time.sleep(1)
    process_bot_signal(3, 'ALARM')
