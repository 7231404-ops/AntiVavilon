#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18 // Layer 1: Core Scheduler
Автономный планировщик задач: 3 пульса в сутки (08:00, 14:00, 20:00) и суточная память (23:59).
"""
import time
import subprocess
from datetime import datetime
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
SCHEDULE_HOURS = {"08:00", "14:00", "20:00"}
LAST_EXECUTED = set()

def tick():
    now_hm = datetime.now().strftime("%H:%M")
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 1. Три раза в день: Пульс и правила
    if now_hm in SCHEDULE_HOURS:
        key = f"pulse_{today}_{now_hm}"
        if key not in LAST_EXECUTED:
            print(f"⏰ [Scheduler] Срабатывание расписания пульса: {now_hm}")
            subprocess.run(["python3", str(BASE_DIR / "telemetry/pulse.py")])
            subprocess.run(["python3", str(BASE_DIR / "rules/engine.py")])
            LAST_EXECUTED.add(key)

    # 2. В конце суток (23:59): Закрытие Daily Memory
    if now_hm == "23:59":
        key = f"memory_{today}"
        if key not in LAST_EXECUTED:
            print("📝 [Scheduler] Сбор суточной цифровой памяти...")
            subprocess.run(["python3", str(BASE_DIR / "control/daily_memory.py")])
            LAST_EXECUTED.add(key)

def loop():
    print("[+] Scheduler Цитадели A18 запущен (Регламент: 08:00, 14:00, 20:00, 23:59)...")
    while True:
        try:
            tick()
            time.sleep(30)
        except Exception as e:
            print(f"[!] Ошибка планировщика: {e}")
            time.sleep(10)

if __name__ == "__main__":
    loop()
