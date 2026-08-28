# -*- coding: utf-8 -*-
import os
import time
import sys
import asyncio

# ==============================================================================
# ANTI-BABYLON MUSIC CORE V3.3.1 (UPDATED INTERFACE)
# ИИ сказал — ИИ сделал как для себя.
# ==============================================================================

PID_FILE = "bot.pid"

def write_pid():
    pid = str(os.getpid())
    with open(PID_FILE, "w") as f:
        f.write(pid)

def get_latest_track():
    """Интерфейсный метод для интеграции с a18_sales_bot.py"""
    return "Anti-Babylon 432Hz Harmony Core - Stream Stable"

async def monitor_audio_stream():
    print("[*] Инициализация звукового движка 432Hz...")
    write_pid()
    
    if not os.path.exists("manifest_432hz.wav"):
        print("[!] Предупреждение: Файл manifest_432hz.wav не найден.")
    
    while True:
        try:
            await asyncio.sleep(60)
        except asyncio.CancelledError:
            print("[-] Музыкальный поток остановлен.")
            break
        except Exception as e:
            print(f"[❌ Сбой потока]: {str(e)}")

if __name__ == "__main__":
    try:
        asyncio.run(monitor_audio_stream())
    except KeyboardInterrupt:
        print("\n[-] Выход из музыкального контура.")
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)
