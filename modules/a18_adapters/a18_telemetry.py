#!/usr/bin/env python3
import shutil
import os
import subprocess

def get_ram_info():
    try:
        with open("/proc/meminfo", "r") as f:
            lines = f.readlines()
        mem_info = {}
        for line in lines:
            parts = line.split(":")
            if len(parts) == 2:
                key = parts[0].strip()
                val = parts[1].split()[0].strip()
                mem_info[key] = int(val)
        
        total_mb = mem_info.get("MemTotal", 0) / 1024
        free_mb = mem_info.get("MemAvailable", mem_info.get("MemFree", 0)) / 1024
        used_pct = ((total_mb - free_mb) / total_mb * 100) if total_mb > 0 else 0
        return round(used_pct, 1), round(free_mb, 1)
    except Exception:
        return 0.0, 0.0

def get_app_pids():
    try:
        output = subprocess.check_output(["pgrep", "-f", "app.py"]).decode().strip()
        pids = [int(p) for p in output.split() if p.isdigit()]
        return pids
    except Exception:
        return []

def get_system_health():
    # 1. Дисковое пространство
    total, used, free = shutil.disk_usage("/")
    disk_used_pct = (used / total) * 100
    
    # 2. Нативная проверка RAM из /proc/meminfo
    ram_used_pct, ram_free_mb = get_ram_info()
    
    # 3. Нативная проверка PID процессов
    app_pids = get_app_pids()

    return {
        "disk_free_gb": round(free / (1024**3), 2),
        "disk_used_pct": round(disk_used_pct, 1),
        "ram_used_pct": ram_used_pct,
        "ram_free_mb": ram_free_mb,
        "app_active": len(app_pids) > 0,
        "app_pids": app_pids
    }

def print_health_report():
    health = get_system_health()
    print("=" * 65)
    print("        A18.SYSTEMS — ТЕЛЕМЕТРИЯ И СОСТОЯНИЕ РЕСУРСОВ        ")
    print("=" * 65)
    status_icon = "🟢 ONLINE" if health["app_active"] else "🔴 OFFLINE"
    print(f"🖥️ Статус ядра Flask (app.py) : {status_icon} (PIDs: {health['app_pids']})")
    print(f"💾 Нагрузка на память (RAM)   : {health['ram_used_pct']}% (Свободно: {health['ram_free_mb']} MB)")
    print(f"💽 Дисковое пространство      : {health['disk_used_pct']}% занято (Свободно: {health['disk_free_gb']} GB)")
    print("=" * 65)

if __name__ == "__main__":
    print_health_report()
