import subprocess
import json

def check_hardware_safety() -> bool:
    try:
        res = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=5)
        if res.returncode == 0 and res.stdout.strip():
            data = json.loads(res.stdout)
            temp = data.get("temperature", 0.0)
            percentage = data.get("percentage", 0)
            print(f"[BatteryGuard] Температура аккумулятора: {temp}°C | Заряд: {percentage}%")
            if temp > 45.0:
                print("[BatteryGuard Warning] ⚠️ Температура выше 45°C! Пауза тяжелых вычислений.")
                return False
    except Exception:
        pass
    return True

if __name__ == "__main__":
    check_hardware_safety()
