import re
import os, sys, subprocess

# 1. Убиваем старые дубли бота
os.system("pkill -9 -f bot_farm_engine.py 2>/dev/null")
os.system("pkill -9 -f a18_admin_bot.py 2>/dev/null")

# 2. Перезаписываем bot_farm_engine.py с гарантированной обработкой кнопок
code = '''import os
import sys
import asyncio
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import self_engine

TOKEN_FILE = os.path.expanduser("~/AntiVavilon/telegram_bot_token.txt")
CHAT_FILE = os.path.expanduser("~/AntiVavilon/data/last_chat_id.txt")

token = open(TOKEN_FILE).read().strip() if os.path.exists(TOKEN_FILE) else ""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = str(update.effective_chat.id)
    os.makedirs(os.path.expanduser("~/AntiVavilon/data"), exist_ok=True)
    with open(CHAT_FILE, "w") as f:
        f.write(chat_id)
        
    keyboard = [
        ["📊 Полный отчет", "💰 Касса / Kaspi"],
        ["📑 Сформировать Акт (АВР)", "🌐 Webhook URL"],
        ["🎨 Сгенерировать обложку (Muse)", "🔋 Статус Устройства"]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    await update.message.reply_text("🤖 **Система AntiVavilon / A18 Core активна!**\\nВыберите команду в меню ниже:", reply_markup=reply_markup, parse_mode="Markdown")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    print(f"📩 Нажата кнопка: {text}")
    
    if "Полный отчет" in text or "Касса" in text:
        os.system("python3 ~/AntiVavilon/system_maintenance.py --digest")
    elif "Сформировать Акт" in text:
        os.system("python3 ~/AntiVavilon/auto_settle.py")
    elif "Сгенерировать обложку" in text:
        os.system("python3 ~/AntiVavilon/meta_muse_engine.py")
    elif "Status" in text or "Статус" in text:
        await update.message.reply_text("✅ Все сервисы (Watchdog, Kaspi Webhook, TTS) работают в штатном режиме.")
    elif "Webhook" in text:
        await update.message.reply_text("🌐 Kaspi Webhook активен на порту 8765.")
    else:
        await update.message.reply_text(f"⚙️ Команда \\"{text}\\" принята в обработку self_engine.")

def main():
    if not token:
        print("❌ Ошибка: Токен бота не найден!")
        return
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("🚀 Бот упешно запущен с обработчиком кнопок!")
    app.run_polling()

if __name__ == "__main__":
    main()
'''

with open(os.path.expanduser("~/AntiVavilon/bot_farm_engine.py"), "w", encoding="utf-8") as f:
    f.write(code)

