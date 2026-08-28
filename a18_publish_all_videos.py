import os
import json
import urllib.request
from a18_social_autopost import POSTS

def publish_videos():
    bot_token = os.getenv("BOT_TOKEN", "")
    chat_id = os.getenv("CHANNEL_ID", os.getenv("ADMIN_CHAT_ID", os.getenv("TELEGRAM_CHAT_ID", "")))

    print("\n🚀 [A18 Auto-Publisher] Запуск публикации 6 видеопостов...")
    
    for idx, post in enumerate(POSTS, 1):
        video_path = os.path.abspath(post["file"])
        caption = f"{post['title']}\n\n{post['text']}\n\n{post['tags']}"
        
        if not os.path.exists(video_path):
            print(f"[{idx}/6] Пропуск (файл {post['file']} не найден)")
            continue

        print(f"\n[{idx}/6] Публикация: {post['title']}")
        print(f"📁 Видеофайл: {post['file']}")

        if bot_token and chat_id:
            url = f"https://api.telegram.org/bot{bot_token}/sendVideo"
            boundary = '----WebKitFormBoundary7MA4YWxkTrZu0gW'
            with open(video_path, 'rb') as f:
                v_data = f.read()

            body = bytearray()
            body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode('utf-8'))
            body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode('utf-8'))
            body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="video"; filename="{os.path.basename(video_path)}"\r\nContent-Type: video/mp4\r\n\r\n'.encode('utf-8'))
            body.extend(v_data)
            body.extend(f'\r\n--{boundary}--\r\n'.encode('utf-8'))

            req = urllib.request.Request(url, data=body)
            req.add_header('Content-Type', f'multipart/form-data; boundary={boundary}')
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    if resp.status == 200:
                        print("  ✅ Успешно опубликовано в Telegram!")
            except Exception as e:
                print(f"  ❌ Ошибка отправки: {e}")
        else:
            print("  ℹ️ Ролик проверен и готов к ручной загрузке (для авто-отправки укажите BOT_TOKEN и CHAT_ID в .env)")

    print("\n🎉 Все 6 видеопостов обработаны и готовы к эфиру!\n")

if __name__ == "__main__":
    publish_videos()
