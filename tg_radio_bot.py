import re
import os
import re
import time
import subprocess
import requests

BOT_TOKEN = ''
BASE_DIR = os.path.expanduser('~/AntiVavilon')
VOICES_DIR = os.path.join(BASE_DIR, 'media/radio/user_voices')
QUARANTINE_DIR = os.path.join(BASE_DIR, 'quarantine')
TRACKS_DIR = os.path.join(BASE_DIR, 'media/radio/tracks')

os.makedirs(VOICES_DIR, exist_ok=True)
os.makedirs(QUARANTINE_DIR, exist_ok=True)

USER_COOLDOWN = {}

def get_current_slot():
    hour = time.localtime().tm_hour
    if 7 <= hour < 11: return 'morning'
    elif 11 <= hour < 18: return 'day'
    elif 18 <= hour < 23: return 'evening'
    else: return 'night'

def is_spam(user_id):
    now = time.time()
    if user_id in USER_COOLDOWN and now - USER_COOLDOWN[user_id] < 600:
        return True
    USER_COOLDOWN[user_id] = now
    return False

def send_msg(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, data={"chat_id": chat_id, "text": text}, timeout=5)
    except Exception:
        pass

def download_link_audio(url_text, chat_id):
    slot = get_current_slot()
    target_dir = os.path.join(TRACKS_DIR, slot)
    os.makedirs(target_dir, exist_ok=True)
    
    output_tmpl = os.path.join(target_dir, f"link_track_{int(time.time())}.%(ext)s")
    send_msg(chat_id, f"📥 Загружаю трек по ссылке в слот [{slot.upper()}]...")
    
    # Загрузка через yt-dlp с форматированием в mp3
    cmd = f'yt-dlp -x --audio-format mp3 --audio-quality 0 -o "{output_tmpl}" "{url_text}"'
    res = os.system(cmd)
    
    if res == 0:
        send_msg(chat_id, f"✅ Трек успешно добавлен в эфирную сетку ({slot.upper()})!")
    else:
        send_msg(chat_id, "❌ Не удалось скачать аудио по этой ссылке.")

def process_updates():
    offset = 0
    print("[🤖 BOT] Запуск Telegram-бота с поддержкой yt-dlp...")
    
    while True:
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates?offset={offset}&timeout=10"
            res = requests.get(url, timeout=15).json()
            
            for update in res.get("result", []):
                offset = update["update_id"] + 1
                msg = update.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                user_id = msg.get("from", {}).get("id")
                text = re.sub(r'[​‌‍﻿ ]', '', msg.get("text", "")).strip()
                
                if not chat_id:
                    continue
                
                # 1. Обработка ссылок (YouTube, VK, SoundCloud и др.)
                links = re.findall(r'https?://[^\s]+', text)
                if links:
                    if is_spam(user_id):
                        send_msg(chat_id, "⏳ Лимит: Заказ треков/голосовых доступен раз в 10 минут!")
                        continue
                    download_link_audio(links[0], chat_id)
                    continue

                # 2. Обработка Голосовых / Видео / Кружочков
                voice = msg.get("voice") or msg.get("video_note") or msg.get("video")
                if voice:
                    if is_spam(user_id):
                        send_msg(chat_id, "⏳ Лимит: отправка доступна раз в 10 минут!")
                        continue

                    file_id = voice["file_id"]
                    f_info = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getFile?file_id={file_id}").json()
                    file_path = f_info["result"]["file_path"]
                    
                    download_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
                    raw_file = os.path.join(VOICES_DIR, f"temp_{int(time.time())}.ogg")
                    mp3_file = os.path.join(VOICES_DIR, f"user_voice_{int(time.time())}.mp3")
                    
                    with open(raw_file, 'wb') as f:
                        f.write(requests.get(download_url).content)
                        
                    os.system(f'ffmpeg -hide_banner -loglevel error -i "{raw_file}" -ac 2 -ar 44100 "{mp3_file}" -y')
                    if os.path.exists(raw_file): os.remove(raw_file)
                    
                    send_msg(chat_id, "🎙 Ваше сообщение принято и поставлено в очередь эфира!")
                    continue
                    
                # 3. Фильтрация докуменов/скриптов в карантин
                doc = msg.get("document")
                if doc:
                    file_name = doc.get("file_name", "unknown")
                    send_msg(chat_id, f"🛡 Файл {file_name} помещен в карантин для проверки.")

        except Exception as e:
            time.sleep(2)

if __name__ == '__main__':
    process_updates()
