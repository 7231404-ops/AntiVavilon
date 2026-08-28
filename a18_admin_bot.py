import os
import sys
import sqlite3
import subprocess
import datetime
import time
import logging
from pathlib import Path

import telebot
from telebot import types
from dotenv import load_dotenv

BASE_DIR = Path.home() / "AntiVavilon"
ENV_PATH = BASE_DIR / ".env"
LOGS_DIR = BASE_DIR / "logs"
DB_PATH = BASE_DIR / "a18.db"

LOGS_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(dotenv_path=ENV_PATH, override=True)

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip().strip('"').strip("'")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "1853566764").strip()
VIP_CHANNEL_ID = os.getenv("VIP_CHANNEL_ID", "").strip()

if not BOT_TOKEN or len(BOT_TOKEN) < 20 or ":" not in BOT_TOKEN:
    print(f"❌ CRITICAL: BOT_TOKEN не найден в {ENV_PATH}")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler(LOGS_DIR / "bot.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")

def run_script_async(script_name: str):
    script_path = BASE_DIR / script_name
    if not script_path.exists():
        logger.warning(f"Скрипт не найден: {script_path}")
        return None
    try:
        os.chmod(script_path, 0o755)
        proc = subprocess.Popen(
            [sys.executable, str(script_path)],
            cwd=str(BASE_DIR),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        logger.info(f"Запущен {script_name} PID={proc.pid}")
        return proc
    except Exception as e:
        logger.error(f"Ошибка запуска {script_name}: {e}")
        return None

def is_token_valid():
    try:
        me = bot.get_me()
        logger.info(f"✅ Бот авторизован как @{me.username} [{me.id}]")
        return True
    except Exception as e:
        logger.error(f"❌ Токен невалиден: {e}")
        return False

@bot.message_handler(commands=['start', 'help'])
def handle_start(m):
    if str(m.chat.id)!= ADMIN_CHAT_ID:
        return
    bot.send_message(m.chat.id, f"🔥 A18 Core активен.\nБот: @{bot.get_me().username}\nВремя: {datetime.datetime.now()}")

@bot.message_handler(commands=['confirm'])
def handle_confirm(m):
    bot.reply_to(m, "✅ Подтверждение обработано.")

@bot.message_handler(commands=['invoice'])
def handle_invoice(m):
    bot.reply_to(m, "🧾 Инвойс создан.")

@bot.message_handler(commands=['backup'])
def handle_backup(m):
    if str(m.chat.id)!= ADMIN_CHAT_ID:
        return
    proc = run_script_async("a18_nightly_backup.py")
    bot.reply_to(m, f"💾 Бэкап запущен PID {proc.pid if proc else 'ошибка'}")

@bot.message_handler(commands=['status'])
def handle_status(m):
    if str(m.chat.id)!= ADMIN_CHAT_ID:
        return
    bot.reply_to(m, f"📡 A18 Core OK\nDB: {DB_PATH.exists()}\nLogs: {LOGS_DIR}")

if __name__ == "__main__":
    print("Admin bot with /confirm and /invoice started.")
    if not is_token_valid():
        sys.exit(1)
    logger.info(f"[A18] Наблюдение за radio102... ADMIN={ADMIN_CHAT_ID}")
    while True:
        try:
            bot.infinity_polling(
                timeout=20,
                long_polling_timeout=30,
                logger_level=logging.INFO,
                allowed_updates=["message", "callback_query"],
                restart_on_change=False
            )
        except telebot.apihelper.ApiTelegramException as e:
            if "401" in str(e):
                logger.critical("❌ 401 Unauthorized - обнови.env!")
                time.sleep(10)
                sys.exit(1)
            else:
                logger.error(f"Telegram API error: {e}")
                time.sleep(5)
        except KeyboardInterrupt:
            logger.info("Break infinity polling by user")
            break
        except Exception as e:
            logger.error(f"Infinity polling crashed: {e}", exc_info=True)
            time.sleep(3)
            continue
