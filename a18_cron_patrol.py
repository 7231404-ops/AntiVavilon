#!/usr/bin/env python3
import time
import subprocess
import datetime

print("🛡 [A18 PATROL ENGINE ACTIVE] Started 24/7 Monitoring Cycle...")

def run_patrol():
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    print(f"[{now}] 🔄 Executing Scheduled Patrol Routine...")
    
    # 1. Проверка железа и АКБ
    subprocess.run(["python3", "/data/data/com.termux/files/home/AntiVavilon/hardware_guard.py"])
    
    # 2. Проверка целостности узлов
    subprocess.run(["python3", "/data/data/com.termux/files/home/AntiVavilon/health_check.py"])
    
    # 3. Резервное копирование БД
    subprocess.run(["python3", "/data/data/com.termux/files/home/AntiVavilon/backup_a18.py"])

if __name__ == '__main__':
    # Первичный запуск при старте
    run_patrol()
    
    # Бесконечный цикл с проверкой каждые 4 часа (14400 секунд)
    while True:
        time.sleep(14400)
        run_patrol()
