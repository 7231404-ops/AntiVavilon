# -*- coding: utf-8 -*-
import time
import os
import sqlite3
from datetime import datetime

# Настройки интервалов (в секундах)
WORK_DURATION = 30   # Сколько секунд активно работаем
SLEEP_DURATION = 180 # Сколько секунд отдыхаем (3 минуты)

def do_active_work():
    """Фаза активной работы скрипта"""
    print(f"\n🚀 [{datetime.now().strftime('%H:%M:%S')}] СТАРТ АКТИВНОЙ ФАЗЫ (Работаем {WORK_DURATION} сек)...")
    
    start_time = time.time()
    ticks = 0
    
    # Цикл активной работы
    while time.time() - start_time < WORK_DURATION:
        ticks += 1
        # Пример полезной работы: проверяем статус СУБД и сканируем лиды
        leads_db = os.path.expanduser("~/AntiVavilon/a18_leads.db")
        leads_count = 0
        if os.path.exists(leads_db):
            try:
                with sqlite3.connect(leads_db) as conn:
                    leads_count = conn.cursor().execute("SELECT COUNT(*) FROM leads").fetchone()[0]
            except Exception:
                pass

        print(f"  ⚡ [Итерация #{ticks}] Мониторинг активен | Лидов в базе: {leads_count} | CPU: Active")
        time.sleep(5) # Пауза 5 сек между итерациями внутри фазы

    print(f"✅ [{datetime.now().strftime('%H:%M:%S')}] Активная фаза завершена ({ticks} итераций).")

def main():
    print("==================================================")
    print("⚙️  A18 ACTIVE WORKER // ЦИКЛИЧЕСКИЙ РЕЖИМ РАБОТЫ")
    print(f"⏱️  Интервал: {WORK_DURATION} сек работы / {SLEEP_DURATION} сек сна")
    print("==================================================")
    
    try:
        while True:
            # 1. Запускаем активную фазу
            do_active_work()
            
            # 2. Переходим в фазу ожидания/сна
            print(f"😴 [{datetime.now().strftime('%H:%M:%S')}] Воркер уходит в сон на {SLEEP_DURATION // 60} мин ({SLEEP_DURATION} сек)...")
            time.sleep(SLEEP_DURATION)
            
    except KeyboardInterrupt:
        print("\n🛑 Воркер остановлен пользователем.")

if __name__ == "__main__":
    main()
