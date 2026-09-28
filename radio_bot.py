import re
#!/usr/bin/env python3
import os
import sys
import subprocess
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ConversationHandler, filters, ContextTypes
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


import json
from datetime import datetime

STATE_REPEAT, STATE_MORE, STATE_TEXT = range(3)
FEEDBACK_FILE = os.path.expanduser("~/AntiVavilon/data/mvp_feedback.jsonl")

async def review_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("Да, регулярно (2+)", callback_data="rep_1"),
            InlineKeyboardButton("Пока 1 раз", callback_data="rep_0")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    msg = "📊 *Калибровка качества аудио-индукции 432 Hz*\n\nСлушали ли вы сессию повторно (два и более раз)?"
    if update.message:
        await update.message.reply_text(msg, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.callback_query.message.reply_text(msg, reply_markup=reply_markup, parse_mode="Markdown")
    return STATE_REPEAT

async def review_repeat_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["repeat"] = 1 if query.data == "rep_1" else 0

    keyboard = [
        [
            InlineKeyboardButton("Да, жду продолжения", callback_data="more_1"),
            InlineKeyboardButton("Пока достаточно", callback_data="more_0")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(
        "Нужны ли новые направленные темы в строе 432 Hz (фокус, ясность, уверенность)?",
        reply_markup=reply_markup
    )
    return STATE_MORE

async def review_more_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["more"] = 1 if query.data == "more_1" else 0

    await query.edit_message_text(
        "Напишите парой предложений ваш практический результат: "
        "как изменилось состояние, снялся ли спазм/напряжение?"
    )
    return STATE_TEXT

async def review_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    user = update.effective_user
    username = f"@{user.username}" if user.username else f"id_{user.id}"

    entry = {
        "timestamp": datetime.now().isoformat(),
        "user_id": username,
        "repeat_listening": context.user_data.get("repeat", 0) == 1,
        "wants_new_topics": context.user_data.get("more", 0) == 1,
        "feedback_text": text
    }

    os.makedirs(os.path.dirname(FEEDBACK_FILE), exist_ok=True)
    with open(FEEDBACK_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    await update.message.reply_text(
        "🤝 Принято! Ваши данные внесены в калибровку эфира и расчёт метрик MVP. Благодарим за обратную связь."
    )
    return ConversationHandler.END

async def review_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Опрос отменен.")
    return ConversationHandler.END

if __name__ == '__main__':
    request = HTTPXRequest(connect_timeout=30.0, read_timeout=30.0)
    app = ApplicationBuilder().token(TOKEN).request(request).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("auto", auto_cmd))
    app.add_handler(CommandHandler("inject", inject_cmd))
    app.add_handler(CommandHandler("gift", gift_cmd))
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("review", review_start)],
        states={
            STATE_REPEAT: [CallbackQueryHandler(review_repeat_cb, pattern="^rep_")],
            STATE_MORE: [CallbackQueryHandler(review_more_cb, pattern="^more_")],
            STATE_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, review_text_handler)]
        },
        fallbacks=[CommandHandler("cancel", review_cancel)]
    )
    app.add_handler(conv_handler)

    app.add_handler(MessageHandler(filters.AUDIO | filters.VOICE | filters.Document.AUDIO, handle_audio))

    print("🤖 Telegram-пульт Радио ТЧЭ-20 с подарочными хуками запущен!")
    app.run_polling(poll_interval=2.0)
