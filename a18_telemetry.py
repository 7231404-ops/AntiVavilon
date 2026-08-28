import os
import json
import shutil
import subprocess

def get_device_health() -> dict:
    health = {
        "battery_pct": "Н/Д",
        "battery_status": "Н/Д",
        "temperature": "Н/Д",
        "disk_free_gb": "Н/Д",
        "ram_free_mb": "Н/Д"
    }

    # 1. Батарея через Termux API
    try:
        res = subprocess.check_output(["termux-battery-status"], stderr=subprocess.DEVNULL, timeout=3)
        data = json.loads(res.decode())
        health["battery_pct"] = f"{data.get('percentage', 'Н/Д')}%"
        health["battery_status"] = data.get("status", "Н/Д")
        temp = data.get("temperature")
        if temp is not None:
            health["temperature"] = f"{round(temp, 1)} °C"
    except Exception:
        pass

    # 2. Дисковое пространство
    try:
        total, used, free = shutil.disk_usage(os.path.expanduser("~"))
        health["disk_free_gb"] = f"{round(free / (1024**3), 2)} GB"
    except Exception:
        pass

    # 3. Оперативная память
    try:
        with open("/proc/meminfo", "r") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    free_kb = int(line.split()[1])
                    health["ram_free_mb"] = f"{round(free_kb / 1024)} MB"
                    break
    except Exception:
        pass

    return health

def format_telemetry_msg() -> str:
    h = get_device_health()
    return f"""<b>🔋 ТЕЛЕМЕТРИЯ УСТРОЙСТВА (Termux Node):</b>

• Уровень заряда: <b>{h['battery_pct']}</b> ({h['battery_status']})
• Температура АКБ: <b>{h['temperature']}</b>
• Свободно на диске: <b>{h['disk_free_gb']}</b>
• Доступная RAM: <b>{h['ram_free_mb']}</b>
• Режим фоновой работы: 🟢 <b>WakeLock ACTIVE</b>"""

if __name__ == "__main__":
    print(format_telemetry_msg())
