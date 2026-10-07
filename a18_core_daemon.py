#!/usr/bin/env python3
import os
import sys
import time
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# Импортируем модули напрямую без создания fork/bash процессов
import a18_auto_healer as healer
import a18_learner as learner

print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] A18 Core Daemon запущен без порождения лишних форков.")

# Запуск веб-дашборда и Telegram-пульта как управляемых subprocess
dashboard_proc = None
tg_proc = None

def maintain_services():
    global dashboard_proc, tg_proc
    
    if dashboard_proc is None or dashboard_proc.poll() is not None:
        log_dash = open(os.path.join(LOG_DIR, "dashboard.log"), "a")
        dashboard_proc = subprocess.Popen([sys.executable, os.path.join(BASE_DIR, "a18_web_dashboard.py")],
                                          stdout=log_dash, stderr=log_dash)
    
    if tg_proc is None or tg_proc.poll() is not None:
        log_tg = open(os.path.join(LOG_DIR, "tg_remote.log"), "a")
        tg_proc = subprocess.Popen([sys.executable, os.path.join(BASE_DIR, "tg_remote_control.py")],
                                   stdout=log_tg, stderr=log_tg)

last_healer_tick = 0
last_learner_tick = 0

try:
    while True:
        maintain_services()
        now = time.time()
        
        # Самолечение каждые 60 секунд (без запуска bash)
        if now - last_healer_tick > 60:
            try:
                healer.heal_registry()
                healer.rotate_heavy_logs()
            except Exception as e:
                pass
            last_healer_tick = now
        
        # Самообучение каждые 120 секунд
        if now - last_learner_tick > 120:
            try:
                learner.learn()
            except Exception as e:
                pass
            last_learner_tick = now
            
        time.sleep(10)
except KeyboardInterrupt:
    if dashboard_proc: dashboard_proc.terminate()
    if tg_proc: tg_proc.terminate()
