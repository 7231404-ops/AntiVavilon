import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID")
VIDEO_DIR = os.path.expanduser("~/AntiVavilon/modules/radio102/videos")

def send_video(filename, caption=""):
    if not BOT_TOKEN or ":" not in BOT_TOKEN:
        print("❌ Ошибка: Переменная BOT_TOKEN в .env не задана или имеет неверный формат.")
        return
    if not ADMIN_ID:
        print("❌ Ошибка: Переменная ADMIN_ID в .env не задана.")
        return

    video_path = os.path.join(VIDEO_DIR, filename)
    if not os.path.exists(video_path):
        print(f"❌ Файл не найден: {video_path}")
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
    print(f"📤 Отправка {filename} (размер: {os.path.getsize(video_path)/1024/1024:.1f} MB)...")
    
    try:
        with open(video_path, 'rb') as vf:
            files = {'video': vf}
            data = {'chat_id': str(ADMIN_ID).strip(), 'caption': caption, 'supports_streaming': True}
            r = requests.post(url, files=files, data=data, timeout=60)
            
        res = r.json()
        if res.get("ok"):
            print("✅ Видео успешно доставлено в Telegram!")
        else:
            print(f"❌ Ответ Telegram API: {res}")
    except Exception as e:
        print(f"❌ Ошибка соединения: {e}")

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "agi_preparation_tiktok.mp4"
    send_video(target, "🎬 Готовый ролик A18 Core")
