import time, subprocess, sys

PROCS = [
    ["python3", "core/a18_telegram_control.py"],
    ["python3", "core/a18_sales_watcher.py"],
    ["python3", "core/a18_scheduler.py"]
]

print("🛡️ [Watchdog v5.3] Мониторинг фоновых служб активирован...")

while True:
    try:
        ps = subprocess.check_output("ps aux", shell=True).decode()
        for cmd in PROCS:
            script = cmd[1]
            if script not in ps:
                print(f"⚠️ Служба {script} остановлена. Перезапуск...")
                subprocess.Popen(["nohup"] + cmd + [">", f"{script}.log", "2>&1", "&"])
    except Exception as e:
        print(f"Watchdog error: {e}")
    time.sleep(10)
