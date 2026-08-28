#!/usr/bin/env python3
import sys
import os
import subprocess
import time
from pathlib import Path

# Добавляем папку app в системный путь для импорта config_paths
sys.path.append(str(Path(__file__).resolve().parent / "app"))
from config_paths import Paths

PID_SALES = Paths.RUN / "sales_bot.pid"
LOG_FILE = Paths.LOGS / "orchestrator.log"

def log_message(msg):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    full_msg = f"{timestamp} | {msg}"
    print(full_msg)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(full_msg + "\n")

def get_pid(pid_file):
    if pid_file.exists():
        try:
            pid = int(pid_file.read_text().strip())
            # Проверяем, существует ли процесс в ОС
            os.kill(pid, 0)
            return pid
        except (ValueError, ProcessLookupError, PermissionError):
            return None
    return None

def start_sales_bot():
    pid = get_pid(PID_SALES)
    if pid:
        log_message(f"🟢 sales_bot уже работает с PID {pid}")
        return

    log_message("🚀 Запуск нового контура app/a18_sales_bot.py...")
    # Запускаем в фоне, перенаправляя выводы в логи
    log_out = open(Paths.LOGS / "sales_bot.log", "a", encoding="utf-8")
    
    proc = subprocess.Popen(
        [sys.executable, str(Paths.BASE / "app" / "a18_sales_bot.py")],
        stdout=log_out,
        stderr=log_out,
        preexec_fn=os.setpgrp if hasattr(os, "setpgrp") else None
    )
    
    PID_SALES.write_text(str(proc.pid))
    log_message(f"✅ sales_bot запущен успешно с PID {proc.pid}")

def stop_sales_bot():
    pid = get_pid(PID_SALES)
    if pid:
        log_message(f"🛑 Остановка sales_bot (PID {pid})...")
        try:
            os.kill(pid, 9)
        except ProcessLookupError:
            pass
        if PID_SALES.exists():
            PID_SALES.unlink()
        log_message("❌ sales_bot остановлен.")
    else:
        log_message("ℹ️ sales_bot не был запущен.")

def status():
    print("=" * 50)
    print("📊 СТАТУС ПЕРЕНОСИМОЙ ЭКОСИСТЕМЫ A18")
    print("=" * 50)
    
    pid = get_pid(PID_SALES)
    status_str = f"🟢 РАБОТАЕТ (PID: {pid})" if pid else "🔴 ОСТАНОВЛЕН"
    print(f"🔹 sales_bot   : {status_str}")
    print(f"📍 Корневой каталог: {Paths.BASE}")
    print(f"🗂 База данных    : {Paths.DB}")
    print("=" * 50)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        start_sales_bot()
    else:
        action = sys.argv[1].lower()
        if action == "start":
            start_sales_bot()
        elif action == "stop":
            stop_sales_bot()
        elif action == "status":
            status()
        elif action == "restart":
            stop_sales_bot()
            time.sleep(1)
            start_sales_bot()
        else:
            print("Использование: python3 super_orchestrator.py [start|stop|restart|status]")
