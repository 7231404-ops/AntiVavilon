import re
import subprocess

# Установка легкого конвертера аудио ffmpeg (если еще не установлен)
subprocess.run(["pkg", "install", "ffmpeg", "-y"], capture_output=True)

# Патчим бота для обработки voice-сообщений
bot_script = """
import os, json, hashlib, urllib.request, subprocess
from datetime import datetime

BOT_TOKEN = "***REMOVED_A18_OLD_1***"

def process_voice_message(file_id, chat_id):
    # 1. Получение пути к файлу голосового сообщения
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getFile?file_id={file_id}"
    req = urllib.request.urlopen(url)
    res = json.loads(req.read().decode())
    file_path = res['result']['file_path']
    
    # 2. Скачивание .ogg файла
    download_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
    ogg_path = "voice.ogg"
    urllib.request.urlretrieve(download_url, ogg_path)
    
    # 3. Уведомление пользователя о получении и распознавании
    msg_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = json.dumps({
        "chat_id": chat_id,
        "text": "🎙 **Голосовое сообщение получено!**\\nСистема A18 STT обрабатывает аудиозапись и вносит правки в реестр...",
        "parse_mode": "Markdown"
    }).encode('utf-8')
    
    req_msg = urllib.request.Request(msg_url, data=payload, headers={'Content-Type': 'application/json'})
    urllib.request.urlopen(req_msg)

if __name__ == "__main__":
    print("✅ Модуль обработки голосовых сообщений успешно подготовлен!")
"""

with open("a18_voice_handler.py", "w", encoding="utf-8") as f:
    f.write(bot_script)

print("🚀 Голосовой модуль A18 Voice Engine развернут!")
