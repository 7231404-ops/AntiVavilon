import os
import requests
import logging
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from learning_engine import apply_learned_rules, add_new_rule
from local_llm import ask_local_llm

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "")
GATEWAY_URL = "http://127.0.0.1:9005"
LOGS_DIR = os.path.expanduser("~/AntiVavilon/logs")

try:
    ALLOWED_USER_ID = int(os.getenv("TELEGRAM_ADMIN_ID", "0"))
except ValueError:
    ALLOWED_USER_ID = 0

headers = {"Authorization": f"Bearer {ADMIN_TOKEN}"}

# Главная клавиатура управления
KEYBOARD = ReplyKeyboardMarkup(
    [["📊 Статус", "🔄 Ротация"], ["📋 Логи", "🎙 Медиа-контур"], ["🧠 Обучение", "📚 Нарратив"]],
    resize_keyboard=True
)

async def check_admin(update: Update) -> bool:
    if ALLOWED_USER_ID == 0 or update.effective_user.id != ALLOWED_USER_ID:
        await update.message.reply_text(f"⛔ Доступ запрещен. ID: `{update.effective_user.id}`", parse_mode="Markdown")
        return False
    return True

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin(update): return
    await update.message.reply_text(
        "🎙️ **AntiVavilon OS Control Center v4.0 (AI Inside)**\n\n"
        "• `/ad <текст>` — Обучаемая генерация ролика\n"
        "• `/ai <запрос>` — Запрос к локальному ИИ Qwen 2.5\n"
        "• `/learn Термин = Транскрипция` — Обучить бота",
        reply_markup=KEYBOARD, parse_mode="Markdown"
    )

async def ai_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin(update): return
    query = " ".join(context.args) if context.args else ""
    if not query:
        await update.message.reply_text("💡 **Пример:** `/ai Напиши текст для радио`", reply_markup=KEYBOARD, parse_mode="Markdown")
        return

    msg = await update.message.reply_text("🧠 *Surzhik LLM генерирует ответ...*", parse_mode="Markdown")
    response = ask_local_llm(query)
    await msg.edit_text(f"🤖 **Surzhik AI:**\n{response}")
    # Отправляем клавиатуру повторно
    await update.message.reply_text("🎛 Панель управления активна", reply_markup=KEYBOARD)

async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin(update): return
    try:
        res = requests.get(f"{GATEWAY_URL}/api/status", timeout=5)
        await update.message.reply_text(f"📡 **Статус узла :9005:**\n```json\n{res.text}\n```", reply_markup=KEYBOARD, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"⚠️ Ошибка Gateway: {e}", reply_markup=KEYBOARD)

async def rotate_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin(update): return
    try:
        res = requests.get(f"{GATEWAY_URL}/api/rotate", headers=headers, timeout=5)
        await update.message.reply_text(f"🔄 **Результат:** {res.json().get('message', 'Ошибка')}", reply_markup=KEYBOARD)
    except Exception as e:
        await update.message.reply_text(f"⚠️ Ошибка ротации: {e}", reply_markup=KEYBOARD)

async def logs_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin(update): return
    try:
        bot_log_path = os.path.join(LOGS_DIR, "tg_bot.log")
        bot_log = ""
        if os.path.exists(bot_log_path):
            with open(bot_log_path, 'r', encoding='utf-8', errors='ignore') as f:
                bot_log = "".join(f.readlines()[-6:])
        await update.message.reply_text(f"📋 **TG Bot Log:**\n```text\n{bot_log or 'Пусто'}\n```", reply_markup=KEYBOARD, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"⚠️ Ошибка чтения логов: {e}", reply_markup=KEYBOARD)

async def learn_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin(update): return
    raw = " ".join(context.args) if context.args else ""
    if "=" not in raw:
        await update.message.reply_text("💡 **Формат:** `/learn ABS = Эй-Би-Эс`", reply_markup=KEYBOARD, parse_mode="Markdown")
        return
    term, phonetic = map(str.strip, raw.split("=", 1))
    res = add_new_rule(term, phonetic)
    await update.message.reply_text(f"🧠 **Результат:** {res}", reply_markup=KEYBOARD, parse_mode="Markdown")

async def ad_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin(update): return
    text = " ".join(context.args) if context.args else ""
    if not text:
        await update.message.reply_text("💡 **Пример:** `/ad Текст`", reply_markup=KEYBOARD, parse_mode="Markdown")
        return
    optimized_text = apply_learned_rules(text)
    try:
        res = requests.post(f"{GATEWAY_URL}/api/generate_ad", headers=headers, json={"text": optimized_text}, timeout=5)
        await update.message.reply_text(f"⚙️ **Фонетика:**\n`{optimized_text}`\n\n📥 **Ответ:**\n```json\n{res.text}\n```", reply_markup=KEYBOARD, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"⚠️ Ошибка генерации: {e}", reply_markup=KEYBOARD)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_admin(update): return
    msg = update.message.text
    if msg == "📊 Статус": await status_cmd(update, context)
    elif msg == "🔄 Ротация": await rotate_cmd(update, context)
    elif msg == "📋 Логи": await logs_cmd(update, context)
    elif msg == "🧠 Обучение": await update.message.reply_text("🧠 Формат: `/learn Термин = Транскрипция`", reply_markup=KEYBOARD)
    elif msg == "🎙 Медиа-контур": await update.message.reply_text("🎙 Edge-TTS + FFmpeg mastering (44.1 kHz).", reply_markup=KEYBOARD)
    elif msg == "📚 Нарратив": await update.message.reply_text("📚 Вещание на 432 Гц.", reply_markup=KEYBOARD)
    else: await start_cmd(update, context)

if __name__ == '__main__':
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("ai", ai_cmd))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("rotate", rotate_cmd))
    app.add_handler(CommandHandler("logs", logs_cmd))
    app.add_handler(CommandHandler("learn", learn_cmd))
    app.add_handler(CommandHandler("ad", ad_cmd))
    app.add_handler(MessageHandler(filters.TEXT, handle_text))
    app.run_polling()
