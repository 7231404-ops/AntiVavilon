#!/usr/bin/env python3
import subprocess
import sys

def main():
    print("🚀 [CRON] Запуск генерации суточного акта...")
    subprocess.run([sys.executable, "daily_act_generator.py"])
    print("🚀 [CRON] Отправка акта в Telegram...")
    subprocess.run([sys.executable, "send_act_to_tg.py"])

if __name__ == "__main__":
    main()
