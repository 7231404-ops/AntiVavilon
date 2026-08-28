import os
import sys
import subprocess
import asyncio
from telegram import Update
from telegram.ext import ContextTypes

BASE_DIR = os.path.expanduser('~/AntiVavilon')

def execute_system_command(cmd):
    """Безопасное выполнение системных команд сервером"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        output = result.stdout if result.stdout else result.stderr
        return True, output.strip()
    except Exception as e:
        return False, str(e)

def apply_code_patch(target_file, new_code):
    """Автоматическое обновление файлов системы"""
    file_path = os.path.join(BASE_DIR, target_file)
    try:
        # Создаем резервную копию перед правкой
        if os.path.exists(file_path):
            os.system(f"cp {file_path} {file_path}.bak")
            
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(new_code)
        return True, f"Файл {target_file} успешно обновлен."
    except Exception as e:
        # Откат при ошибке
        if os.path.exists(f"{file_path}.bak"):
            os.system(f"mv {file_path}.bak {file_path}")
        return False, f"Ошибка записи в {target_file}: {e}"

def self_restart_service(service_name="bot_farm_engine.py"):
    """Самоперезапуск сервисов после внесения правок"""
    os.system(f"pkill -9 -f {service_name} 2>/dev/null")
    os.system(f"nohup python3 -u {BASE_DIR}/{service_name} >> {BASE_DIR}/data/bot.log 2>&1 &")
    return f"Сервис {service_name} успешно перезапущен."

if __name__ == "__main__":
    print("🤖 Self-Maintenance Engine интегрирован!")
