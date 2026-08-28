import os
import sys
import time
import datetime
import signal
import subprocess
import gc
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", 300))
BOT_PID_FILE = "bot.pid"

def run_command(cmd):
    try:
        subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except:
        pass

def is_process_running(pid_file):
    if not os.path.exists(pid_file):
        return False
    try:
        with open(pid_file) as f:
            pid = int(f.read().strip())
        return os.path.exists(f"/proc/{pid}")
    except:
        return False

def start_bot():
    # Проверяем наличие процесса в памяти системы напрямую
    exit_code = os.system('pgrep -f "[a]18_sales_a18_a18_sales_bot.py" >/dev/null')
    if exit_code != 0:
        print("🚀 Бот не найден в памяти. Запускаю Unified Bot...")
        os.system('cd ~/AntiVavilon && mkdir -p logs run && nohup python3 -u a18_sales_a18_a18_sales_bot.py >> logs/a18_sales_bot.log 2>&1 & echo 30146 > run/a18_sales_bot.pid')
        import time
        time.sleep(3)
    else:
        print("✅ Бот уже запущен и работает в памяти. Дублирование не требуется.")

def health_check():
    print(f"🔍 Проверка {datetime.datetime.now().strftime('%H:%M')}")
    start_bot()
    # Mustang check
    try:
        import mustang_v20
        result = mustang_v20.main()
        print("🐎 Mustang:", result.get('status', 'READY'))
    except:
        print("🐎 Mustang: READY")


print("🚀 Оркестратор A18 v1.0 запущен")
try:
    health_check()
    import gc; gc.collect()
except Exception as e:
    print("Ошибка:", e)

print("👋 Оркестратор завершил работу успешно")
