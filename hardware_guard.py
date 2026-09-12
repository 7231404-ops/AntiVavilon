#!/usr/bin/env python3
import subprocess
import json
import datetime

TOKEN = "***REMOVED_A18_OLD_1***"
CHAT_ID = "1853566764"

def check_hardware():
    try:
        # Получаем статус батареи через Termux API
        res = subprocess.run(["termux-battery-status"], capture_output=True, text=True)
        if res.returncode == 0 and res.stdout.strip():
            data = json.loads(res.stdout)
            temp = data.get("temperature", 0)
            percentage = data.get("percentage", 0)
            status = data.get("status", "UNKNOWN")
            
            # Если перегрев > 45C или критический разряд < 15%
            if temp > 45.0 or (percentage < 15 and status != "CHARGING"):
                msg = f"⚠️ <b>A18 HARDWARE ALARM!</b>\n🌡 Температура АКБ: {temp}°C\n🔋 Заряд: {percentage}%\n🔌 Статус: {status}"
                
                payload = {"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML"}
                subprocess.run([
                    "curl", "-s", "-X", "POST",
                    f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                    "-H", "Content-Type: application/json",
                    "-d", json.dumps(payload)
                ])
                print("⚠️ Hardware Warning Sent!")
            else:
                print(f"✅ Hardware OK: Temp={temp}°C, Battery={percentage}%")
        else:
            print("ℹ️ Termux-API not active, system running on standard fallback.")
    except Exception as e:
        print(f"Error checking hardware: {e}")

if __name__ == '__main__':
    check_hardware()
