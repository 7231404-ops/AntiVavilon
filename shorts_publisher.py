import os
import glob
import asyncio
from telegram import Bot

BASE_DIR = os.path.expanduser('~/AntiVavilon')
SHORTS_DIR = os.path.join(BASE_DIR, 'media/video/ready_shorts')
TOKENS_PATH = os.path.join(BASE_DIR, 'tokens.txt')

# Для отправки в ЛС используем число без кавычек
# Если будешь отправлять в канал — укажи строку, например: "-1001234567890" или "@channel_username"
CHANNEL_ID = 1853566764

def get_primary_token():
    if os.path.exists(TOKENS_PATH):
        with open(TOKENS_PATH, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and ':' in line:
                    return line
    return None

async def publish_latest_short():
    token = get_primary_token()
    if not token:
        print("[!] Ошибка: Токен для публикации не найден.")
        return

    videos = glob.glob(os.path.join(SHORTS_DIR, "*.mp4"))
    if not videos:
        print("[!] Нет готовых роликов в ready_shorts/ для публикации.")
        return

    latest_video = max(videos, key=os.path.getctime)
    print(f"[📤 PUBLISHER] Отправка видео пользователю/в канал: {os.path.basename(latest_video)}")

    bot = Bot(token=token)
    
    caption = (
        "🎙 <b>ПРЯМОЙ ЭФИР: AntiVavilon Radio</b>\n\n"
        "⚡️ Новый вокальный трек и эфирный разговор ведущих уже в ротации!\n\n"
        "🎧 <i>Присылайте свои голосовые и треки в бота для попадания в эфир.</i>\n\n"
        "#AntiVavilon #SunoAI #Radio #Караганда #Костанай #AI_Music"
    )

    try:
        with open(latest_video, 'rb') as video_file:
            await bot.send_video(
                chat_id=CHANNEL_ID,
                video=video_file,
                caption=caption,
                parse_mode="HTML",
                supports_streaming=True
            )
        print(f"[✓ SUCCESS] Ролик {os.path.basename(latest_video)} успешно отправлен!")
        
        # Перенос в архив после публикации
        archive_dir = os.path.join(SHORTS_DIR, 'published')
        os.makedirs(archive_dir, exist_ok=True)
        os.rename(latest_video, os.path.join(archive_dir, os.path.basename(latest_video)))

    except Exception as e:
        print(f"[!] Ошибка отправки в Telegram: {e}")

if __name__ == '__main__':
    asyncio.run(publish_latest_short())
