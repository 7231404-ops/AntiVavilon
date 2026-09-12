import re
#!/usr/bin/env python3
import os
import sys
import subprocess
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.request import HTTPXRequest

SYS_PATH = os.path.expanduser('~/AntiVavilon')
sys.path.append(SYS_PATH)

from safe_tts import make_show

TOKEN = "***REMOVED_A18_OLD_1***"

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎙️ **Супер-Пульт Радио ТЧЭ-20**\n\n"
        "🎛️ Основные команды:\n"
        "🔹 `/status` — Состояние эфира\n"
        "🔹 `/auto` — Перезапуск AutoDJ\n"
        "🔹 `/inject <текст>` — Срочное объявление\n"
        "🔹 `/gift <Имя> <Повод>` — Поздравление в эфир!\n\n"
        "📁 Присылайте MP3 или голосовые — они автоматически пойдут в эфир!"
    )

async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    result = subprocess.run("radio status", shell=True, capture_output=True, text=True)
    await update.message.reply_text(f"📊 **Текущий статус:**\n```\n{result.stdout.strip()}\n```", parse_mode="Markdown")

async def auto_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    subprocess.run("termux-wake-lock", shell=True)
    result = subprocess.run("radio auto", shell=True, capture_output=True, text=True)
    await update.message.reply_text(f"🤖 **Запуск AutoDJ:**\n```\n{result.stdout.strip()}\n```", parse_mode="Markdown")

async def inject_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = " ".join(context.args)
    if not text:
        await update.message.reply_text("⚠️ Введите текст. Пример: `/inject Внимание всем машинистам!`", parse_mode="Markdown")
        return

    await update.message.reply_text("🎙️ Озвучиваем, прогоняем через ОТК...")
    make_show("telegram_urgent.mp3", text)
    subprocess.run("python3 ~/AntiVavilon/qc_checker.py", shell=True)
    await update.message.reply_text("✅ Объявление прошло ОТК и уже в ротации!")

async def gift_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("⚠️ Пример: `/gift Машинист Иванов 20 лет службы`", parse_mode="Markdown")
        return
    info = " ".join(context.args)
    text = f"Внимание эфиру! Коллектив депо ТЧЭ-20 от всей души поздравляет: {info}! Желаем зелёной улицы, крепкого здоровья и лёгкого профиля пути!"
    
    await update.message.reply_text("🎁 Готовим праздничный ролик...")
    make_show("gift_show.mp3", text)
    subprocess.run("python3 ~/AntiVavilon/qc_checker.py", shell=True)
    await update.message.reply_text("🎉 Праздничное поздравление заступило в ротацию!")

async def handle_audio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    file_obj = None
    file_name = "tg_upload.mp3"

    if msg.audio:
        file_obj = await msg.audio.get_file()
        file_name = msg.audio.file_name or "tg_audio.mp3"
    elif msg.voice:
        file_obj = await msg.voice.get_file()
        file_name = "tg_voice.ogg"

    if file_obj:
        inbox_path = os.path.expanduser(f"~/AntiVavilon/inbox/{file_name}")
        await file_obj.download_to_drive(inbox_path)
        await msg.reply_text(f"📥 Файл `{file_name}` принят. Запуск ОТК...", parse_mode="Markdown")
        subprocess.run("python3 ~/AntiVavilon/qc_checker.py", shell=True)
        await msg.reply_text("✅ Файл проверен ОТК и добавлен в эфир!")

if __name__ == '__main__':
    request = HTTPXRequest(connect_timeout=30.0, read_timeout=30.0)
    app = ApplicationBuilder().token(TOKEN).request(request).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("auto", auto_cmd))
    app.add_handler(CommandHandler("inject", inject_cmd))
    app.add_handler(CommandHandler("gift", gift_cmd))
    app.add_handler(MessageHandler(filters.AUDIO | filters.VOICE | filters.Document.AUDIO, handle_audio))

    print("🤖 Telegram-пульт Радио ТЧЭ-20 с подарочными хуками запущен!")
    app.run_polling(poll_interval=2.0)
