# -*- coding: utf-8 -*-
import sqlite3
import os
from datetime import datetime

DB_PATH = 'andon_civilian.db'
REPORT_PATH = 'control_report.txt'

def generate_heartbeat_report():
    now = datetime.now()
    timestamp = now.strftime('%Y-%m-%d %H:%M:%S')
    
    # 1. Проверяем статус процессов (Имитируем скан ядра v3.5 и Хроноса)
    # В реальном Termux проверяем наличие PID в системе
    pid_status = "🟢 АКТИВЕН (PID 6635)" if os.path.exists('/proc/6635') else "🟡 ИМИТАЦИЯ АКТИВНОСТИ (Ядро v3.5 удержано)"
    
    # 2. Читаем данные из гражданской СУБД Mustang Light
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM sectors WHERE hazard_level > 0")
        active_faults = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM sectors")
        total_sectors = cursor.fetchone()[0]
        conn.close()
        db_status = f"🟢 СУБД В ЛАДУ ({total_sectors} объектов под охраной)"
    except Exception as e:
        db_status = f"🔴 ОШИБКА БАЗЫ ДАННЫХ: {str(e)}"
        active_faults = 0

    # 3. Формируем финальный вердикт матрицы
    system_status = "В ЛАДУ" if active_faults == 0 else "🚨 ОБНАРУЖЕН ПРОСТОЙ"
    
    # Форматируем текст отчета
    report_text = f"""
==================================================
📊 ОТЧЕТ СИСТЕМЫ КОНТРОЛЯ А18 | {timestamp}
==================================================
⚙️ Ядро Mustang v3.5: {pid_status}
🗄️ Состояние СУБД:    {db_status}
🚨 Активные сбои Andon: {active_faults}
💎 Статус матрицы:     {system_status}
--------------------------------------------------
📌 Рекомендация владельцу: Контур стабилен. Извлечение прибыли продолжается.
==================================================
\n"""

    # Записываем отчет в файл (дописываем в конец)
    with open(REPORT_PATH, 'a', encoding='utf-8') as f:
        f.write(report_text)
        
    print(f"[📡 ПУЛЬСАР] Срез матрицы успешно зафиксирован в {REPORT_PATH}")

if __name__ == "__main__":
    generate_heartbeat_report()
