import os
import sys
import subprocess
import tarfile
from datetime import datetime
import asyncio
from telegram import Bot

BASE_DIR = os.path.expanduser('~/AntiVavilon')
TOKEN_FILE = os.path.join(BASE_DIR, 'telegram_bot_token.txt')
CHAT_FILE = os.path.join(BASE_DIR, 'data/last_chat_id.txt')
DB_PATH = os.path.join(BASE_DIR, 'data/finance.db')
PIPELINE_PATH = os.path.join(BASE_DIR, 'pipeline.json')

def get_credentials():
    token = open(TOKEN_FILE).read().strip() if os.path.exists(TOKEN_FILE) else None
    chat_id = open(CHAT_FILE).read().strip() if os.path.exists(CHAT_FILE) else None
    return token, chat_id

def is_process_running(process_name):
    cmd = f"pgrep -f '{process_name}'"
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return bool(result.stdout.strip())

async def send_alert(message):
    token, chat_id = get_credentials()
    if token and chat_id:
        try:
            bot = Bot(token=token)
            await bot.send_message(chat_id=chat_id, text=message, parse_mode="HTML")
        except Exception as e:
            print(f"⚠️ Ошибка отправки алерта: {e}")

def check_and_recover():
    """Проверка и перезапуск упавших процессов"""
    services = {
        "bot_farm_engine.py": f"nohup python3 -u {BASE_DIR}/bot_farm_engine.py >> {BASE_DIR}/data/bot.log 2>&1 &",
        "kaspi_webhook.py": f"nohup python3 -u {BASE_DIR}/kaspi_webhook.py >> {BASE_DIR}/data/webhook.log 2>&1 &"
    }
    
    for script_name, start_cmd in services.items():
        if not is_process_running(script_name):
            print(f"⚠️ [WATCHDOG] Процесс {script_name} не найден! Перезапуск...")
            subprocess.run(start_cmd, shell=True)
            asyncio.run(send_alert(f"⚠️ <b>System Watchdog Alert</b>\n\nПроцесс <code>{script_name}</code> упал и был автоматически перезапущен!"))
        else:
            print(f"✅ [WATCHDOG] Процесс {script_name} работает штатно.")

async def make_and_send_backup():
    """Создание и отправка бэкапа базы и воронки в TG"""
    token, chat_id = get_credentials()
    if not token or not chat_id:
        return

    backup_dir = os.path.join(BASE_DIR, 'data/backups')
    os.makedirs(backup_dir, exist_ok=True)
    
    date_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"backup_{date_str}.tar.gz"
    archive_path = os.path.join(backup_dir, archive_name)

    with tarfile.open(archive_path, "w:gz") as tar:
        if os.path.exists(DB_PATH):
            tar.add(DB_PATH, arcname="finance.db")
        if os.path.exists(PIPELINE_PATH):
            tar.add(PIPELINE_PATH, arcname="pipeline.json")

    bot = Bot(token=token)
    caption = f"🛡 <b>АВТО-БЭКАП СИСТЕМЫ A18 CORE</b>\n\nДата: <code>{datetime.now().strftime('%d.%m.%Y %H:%M')}</code>\nВ архиве: <code>finance.db</code>, <code>pipeline.json</code>"
    
    with open(archive_path, 'rb') as doc:
        await bot.send_document(chat_id=chat_id, document=doc, caption=caption, parse_mode="HTML")
    print(f"✅ [BACKUP] Архив {archive_name} отправлен в Telegram.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--backup":
        asyncio.run(make_and_send_backup())
    else:
        check_and_recover()
