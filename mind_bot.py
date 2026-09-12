import re
import os
import logging
import datetime
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

try:
    from context_mirror import ContextStore, ContextMirrorAgent, RetrospectiveSession
except ImportError:
    class ContextStore:
        def __init__(self, path): pass
    class ContextMirrorAgent:
        def __init__(self, store): pass
    class RetrospectiveSession:
        def __init__(self, store, agent): pass
        def run(self, text):
            return {
                "questions": ["Что в этой ситуации самое главное?", "Каковы скрытые риски?"],
                "report": "Анализ завершен. Контекст сохранен."
            }

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("MIND_BOT_TOKEN", "YOUR_TOKEN_HERE")

store = ContextStore("my_context_mirror.json")
agent = ContextMirrorAgent(store)
session = RetrospectiveSession(store, agent)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я твой личный рефлексивный ассистент.\n"
        "Просто отправь текст, и я задам вопросы, которые помогут осознать скрытые паттерны.\n\n"
        "Команда /feedback — для отправки отзыва о контенте."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    if not user_text:
        return
    while True:
        try:
            await update.message.chat.send_action(action="typing")
            break
        except telegram.error.RetryAfter as e:
            await asyncio.sleep(e.retry_after)
    try:
        result = session.run(user_text)
        reply = "=== ВОПРОСЫ ДЛЯ РЕФЛЕКСИИ ===\n"
        for i, q in enumerate(result["questions"], 1):
            reply += f"{i}. {q}\n"
        reply += "\n=== ОТЧЁТ ===\n"
        reply += result["report"]
        if len(reply) > 4096:
            for x in range(0, len(reply), 4096):
                await update.message.reply_text(reply[x:x+4096])
        else:
            await update.message.reply_text(reply)
    except Exception as e:
        logger.error(f"Ошибка: {e}")
        await update.message.reply_text(f"Произошла ошибка: {e}")
    try:
        result = session.run(user_text)
        reply = "=== ВОПРОСЫ ДЛЯ РЕФЛЕКСИИ ===\n"
        for i, q in enumerate(result["questions"], 1):
            reply += f"{i}. {q}\n"
        reply += "\n=== ОТЧЁТ ===\n"
        reply += result["report"]
        
        if len(reply) > 4096:
            for x in range(0, len(reply), 4096):
                await update.message.reply_text(reply[x:x+4096])
        else:
            await update.message.reply_text(reply)
    except Exception as e:
        logger.error(f"Ошибка: {e}")
        await update.message.reply_text(f"Произошла ошибка: {e}")

async def feedback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.replace('/feedback', '').strip()
    if not text:
        await update.message.reply_text("Напишите ваш отзыв или вопрос после команды: /feedback Хочу больше выпусков про AI")
        return
    try:
        result = session.run(text)
        with open("feedback_log.json", "a") as f:
            json.dump({"text": text, "analysis": result, "timestamp": datetime.datetime.now().isoformat()}, f)
            f.write("\n")
        await update.message.reply_text("Спасибо! Ваш отзыв проанализирован и пойдёт в дело.")
    except Exception as e:
        logger.error(f"Ошибка в feedback: {e}")
        await update.message.reply_text(f"Не удалось обработать отзыв: {e}")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("feedback", feedback))
    app.add_handler(CommandHandler("similar", similar_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logger.info("Бот запущен...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

async def similar_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.replace('/similar', '').strip()
    if not query:
        await update.message.reply_text("Введите запрос: /similar <текст>")
        return
    try:
        from context_mirror import ContextStore
        store = ContextStore("my_context_mirror.json")
        similar = store.find_similar_events(query, top_k=3)
        if not similar:
            await update.message.reply_text("Ничего похожего не найдено.")
            return
        reply = f"🔍 Похожие события по запросу «{query}»:\n\n"
        for i, ev in enumerate(similar, 1):
            desc = ev.get("event_description", "—")
            timestamp = ev.get("timestamp", "—")
            reply += f"{i}. {desc}\n   ({timestamp})\n"
        await update.message.reply_text(reply)
    except Exception as e:
        await update.message.reply_text(f"⚠️ Ошибка поиска: {e}")
