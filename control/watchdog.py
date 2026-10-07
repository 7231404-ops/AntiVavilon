#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18 // Layer 5: Operational Watchdog & Self-Healing
Автономный сторожевой модуль самоконтроля и восстановления процессов.
"""
import os
import sys
import time
import socket
import shutil
import sqlite3
import subprocess
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
sys.path.insert(0, str(BASE_DIR))

from core.event_bus import publish
from core.audit import record_audit as log_audit_entry
from control.bot_gateway import send_message_idempotent

DB_PATH = BASE_DIR / "core/state.db"
LOGS_DIR = BASE_DIR / "logs"

def check_process_alive(pattern: str) -> bool:
    try:
        out = subprocess.check_output(["pgrep", "-f", pattern]).decode().strip()
        return len(out) > 0
    except subprocess.CalledProcessError:
        return False

def check_db_health() -> bool:
    try:
        with sqlite3.connect(DB_PATH, timeout=5) as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            return cur.fetchone()[0] == 1
    except Exception:
        return False

def check_http_port(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(2)
        return s.connect_ex(("127.0.0.1", port)) == 0

def run_healthcheck():
    issues = []
    
    # 1. Проверка базы данных
    if not check_db_health():
        issues.append("DB_LOCKED_OR_CORRUPT")

    # 2. Проверка и самовосстановление Dashboard
    port_file = LOGS_DIR / "current_web_port.txt"
    port = int(port_file.read_text().strip()) if port_file.exists() else 8092
    
    if not check_process_alive("control/web/app.py") or not check_http_port(port):
        # Восстановление веб-панели
        subprocess.Popen(
            ["python3", str(BASE_DIR / "control/web/app.py")],
            stdout=open(LOGS_DIR / "web_panel.log", "a"),
            stderr=subprocess.STDOUT,
            preexec_fn=os.setpgrp
        )
        time.sleep(1)
        issues.append("DASHBOARD_RESTARTED")

    # 3. Проверка и самовосстановление Scheduler
    if not check_process_alive("core/scheduler.py"):
        subprocess.Popen(
            ["python3", "-u", str(BASE_DIR / "core/scheduler.py")],
            stdout=open(LOGS_DIR / "scheduler.log", "a"),
            stderr=subprocess.STDOUT,
            preexec_fn=os.setpgrp
        )
        time.sleep(1)
        issues.append("SCHEDULER_RESTARTED")

    # 4. Проверка диска (критический порог 2 GB)
    _, _, free = shutil.disk_usage(Path.home())
    free_gb = free / (1024 ** 3)
    if free_gb < 2.0:
        issues.append(f"LOW_DISK_SPACE_{round(free_gb, 1)}GB")

    # Реакция на инциденты
    if issues:
        alert_msg = f"⚠️ <b>Citadel Watchdog Alert</b>\nУзел: ТЧ-20 Костанай\nПроблемы:\n" + "\n".join(f"• {x}" for x in issues)
        print(f"[!] Инциденты обнаружены: {issues}")
        
        # Фиксация в аудит и шину
        publish("system.warning", {"issues": issues, "timestamp": time.time()})
        log_audit_entry("WATCHDOG_HEALING_TRIGGERED", {"issues": issues})
        
        # Экстренное уведомление в Telegram с уникальным суточным хэшем
        import hashlib
        idemp = hashlib.sha256(f"watchdog_{issues}_{int(time.time() // 300)}".encode()).hexdigest()
        send_message_idempotent(alert_msg, idempotency_key=idemp, topic="system.alert")
    else:
        print("[+] [Watchdog] Все системы узла в норме: DB, Dashboard, Scheduler, Disk.")

if __name__ == "__main__":
    run_healthcheck()
