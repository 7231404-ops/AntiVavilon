import re
import os
import sqlite3
import telebot
from telebot import types
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

if not BOT_TOKEN:
    print("❌ BOT_TOKEN не найден в ~/.AntiVavilon/.env")
    exit(1)

bot = telebot.TeleBot(BOT_TOKEN.strip())
DB_PATH = os.path.expanduser("~/AntiVavilon/data/a18.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# Инициализация БД
conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    utm_source TEXT,
    status TEXT DEFAULT 'lead',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()
conn.close()

def record_user(user_id, username, first_name, utm):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("""
            INSERT INTO users (user_id, username, first_name, utm_source)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET utm_source=excluded.utm_source
        """, (user_id, username, first_name, utm))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"DB Error: {e}")

@bot.message_handler(commands=['start'])
def start_cmd(message):
    args = message.text.split()[1:] if len(message.text.split()) > 1 else ["direct"]
    utm = args[0]
    record_user(message.from_user.id, message.from_user.username, message.from_user.first_name, utm)

    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_radio = types.InlineKeyboardButton("📻 Слушать эфир Radio102", callback_data="listen_radio")
    btn_vip = types.InlineKeyboardButton("⚡️ Доступ к ядру A18 (VIP)", callback_data="buy_vip")
    markup.add(btn_radio, btn_vip)

    text = (
        f"👋 Приветствуем в системе **A18 Core // Anti-Babylon**!\n\n"
        f"Вы подключились к независимому медиа- и технологическому узлу.\n"
        f"Источник перехода: `{utm}`\n\n"
        f"Выберите действие ниже 👇"
    )
    bot.send_message(message.chat.id, text, reply_markup=markup, parse_mode="Markdown")

@bot.message_handler(commands=['radio'])
def radio_cmd(message):
    send_radio_player(message.chat.id)

def send_radio_player(chat_id):
    media_dir = os.path.expanduser("~/AntiVavilon/modules/radio102/media")
    # Берем свежий выпуск
    sample_track = os.path.join(media_dir, "05_agi_concept_ru.mp3")
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_next = types.InlineKeyboardButton("🔄 Следующий спецвыпуск", callback_data="next_track")
    btn_donate = types.InlineKeyboardButton("💳 Поддержать вещание (Kaspi)", callback_data="buy_vip")
    markup.add(btn_next, btn_donate)

    text = "🎙 **RADIO 102 // ЭФИР ВЫПУСКА: ЧТО ТАКОЕ НАСТОЯЩИЙ AGI**"
    
    if os.path.exists(sample_track):
        with open(sample_track, 'rb') as audio:
            bot.send_audio(chat_id, audio, caption=text, reply_markup=markup, parse_mode="Markdown")
    else:
        bot.send_message(chat_id, "📻 Радиовещание активно на сервере. Ожидайте следующий блок.", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    if call.data == "listen_radio":
        send_radio_player(call.message.chat.id)
    elif call.data == "buy_vip":
        text = (
            "💳 **Активация VIP-доступа к ядру A18**\n\n"
            "1. Переведите сумму подписки на Kaspi Gold:\n"
            "`+7 700 000 00 00` (Сергей Петрович)\n"
            "2. В комментарии укажите ваш ID: `" + str(call.from_user.id) + "`\n\n"
            "⚡️ После оплаты бот автоматически откроет закрытые модули."
        )
        bot.send_message(call.message.chat.id, text, parse_mode="Markdown")
    elif call.data == "next_track":
        media_dir = os.path.expanduser("~/AntiVavilon/modules/radio102/media")
        track = os.path.join(media_dir, "04_deepmind_story_ru.mp3")
        if os.path.exists(track):
            with open(track, 'rb') as audio:
                bot.send_audio(call.message.chat.id, audio, caption="🎙 **RADIO 102 // ИСТОРИЯ DEEPMIND**", parse_mode="Markdown")

print("🚀 Бот-воронка A18 с поддержкой Radio102 запущена...")
bot.infinity_polling()
