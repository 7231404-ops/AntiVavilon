import os
import requests
import telebot

# Читаем токен из окружения или файла конфигурации
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TOKEN:
    # Если переменная не задана в шелле, считываем из .env
    if os.path.exists(".env"):
        with open(".env") as f:
            for line in f:
                if line.startswith("TELEGRAM_BOT_TOKEN="):
                    TOKEN = line.strip().split("=", 1)[1].replace('"', '').replace("'", "")

bot = telebot.TeleBot(TOKEN)
TARGET_PATH = os.path.expanduser("~/AntiVavilon/public/media/vysotsky_steppe.mp3")
os.makedirs(os.path.dirname(TARGET_PATH), exist_ok=True)

@bot.message_handler(content_types=['audio', 'document', 'voice'])
def handle_audio(message):
    file_id = None
    if message.audio:
        file_id = message.audio.file_id
    elif message.document:
        file_id = message.document.file_id
    elif message.voice:
        file_id = message.voice.file_id

    if file_id:
        file_info = bot.get_file(file_id)
        downloaded = bot.download_file(file_info.file_path)
        with open(TARGET_PATH, 'wb') as f:
            f.write(downloaded)
        bot.reply_to(message, "✅ Трек успешно интегрирован в витрину узла Kostanay TCH-20!")
        print("Файл сохранен: vysotsky_steppe.mp3")

print("Приемник медиафайлов запущен. Ожидание аудиосообщения в Telegram...")
bot.infinity_polling()
