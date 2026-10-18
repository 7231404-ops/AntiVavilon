#!/usr/bin/env python3
import subprocess
import sys
import time

print(">>> [1/5] Синхронизация онтологической памяти...")
subprocess.run([sys.executable, "/data/data/com.termux/files/home/AntiVavilon/scripts/lore_memory_engine.py"], check=True)

print(">>> [2/5] Проверка актуальности очереди и ротации...")
subprocess.run([sys.executable, "-c", "import tubeteika_web_radio; tubeteika_web_radio.build_smart_playlist()"], 
               cwd="/data/data/com.termux/files/home/AntiVavilon/scripts", check=True)

print(">>> [3/5] Перезапуск эфирного узла...")
subprocess.run(["av", "restart"], check=True)

print(">>> [4/5] Ожидание смещения вещания (12с)...")
time.sleep(12)

print(">>> [5/5] Фиксация здоровья и регламентный аудит...")
subprocess.run([sys.executable, "/data/data/com.termux/files/home/AntiVavilon/scripts/av_health.py"], check=True)
subprocess.run([sys.executable, "/data/data/com.termux/files/home/AntiVavilon/scripts/av_report.py"], check=True)

print("[OK] Автономный ежедневный цикл av daily завершен успешно.")
