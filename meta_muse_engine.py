import os
import sys
import asyncio
import json
import urllib.request
import urllib.parse
from telegram import Bot

TOKEN_FILE = os.path.expanduser('~/AntiVavilon/telegram_bot_token.txt')
CHAT_FILE = os.path.expanduser('~/AntiVavilon/data/last_chat_id.txt')
AUDIO_PATH = os.path.expanduser('~/AntiVavilon/03_news_kostanay_ru.mp3')
COVER_PATH = os.path.expanduser('~/AntiVavilon/data/news_cover.jpg')

META_API_KEY = os.getenv("MODEL_API_KEY")

def generate_news_cover(prompt="Sunny day in Kostanay city center, high resolution, photorealistic"):
    print(f"🎨 [IMAGE GEN] Создаем обложку: '{prompt}'...")
    os.makedirs(os.path.dirname(COVER_PATH), exist_ok=True)
    
    # 1. Если есть реальный ключ Meta Model API
    if META_API_KEY:
        try:
            req = urllib.request.Request(
                "https://api.meta.ai/v1/images/generations",
                headers={
                    "Authorization": f"Bearer {META_API_KEY}",
                    "Content-Type": "json"
                },
                data=json.dumps({"model": "muse-image-1.0", "prompt": prompt, "size": "1024x1024"}).encode('utf-8')
            )
            with urllib.request.urlopen(req) as response:
                res_data = json.loads(response.read().decode())
                img_url = res_data['data'][0]['url']
                urllib.request.urlretrieve(img_url, COVER_PATH)
                print("✅ Обложка сгенерирована через Meta API!")
                return COVER_PATH
        except Exception as e:
            print(f"⚠️ Ошибка Meta API: {e}")

    # 2. Авто-резерв (Fallback Engine без зависимостей)
    try:
        encoded_prompt = urllib.parse.quote(prompt)
        img_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true"
        req = urllib.request.Request(img_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req) as resp, open(COVER_PATH, 'wb') as f:
            f.write(resp.read())
        print(f"✅ Обложка готова: {COVER_PATH}")
        return COVER_PATH
    except Exception as e:
        print(f"❌ Ошибка генератора обложек: {e}")
        return None

async def send_podcast_package():
    token = open(TOKEN_FILE).read().strip() if os.path.exists(TOKEN_FILE) else None
    chat_id = open(CHAT_FILE).read().strip() if os.path.exists(CHAT_FILE) else None

    if not token or not chat_id:
        print("❌ Не найден token или chat_id!")
        return

    bot = Bot(token=token)
    cover_file = generate_news_cover("Kostanay Kazakhstan city landscape, bright sunny day, editorial 4k photo")

    caption = "🎙 <b>НОВОСТИ И ПОГОДА КОСТАНАЯ</b>\n\n🖼 <i>Обложка сгенерирована нейросетью</i>"

    if cover_file and os.path.exists(cover_file):
        with open(cover_file, 'rb') as photo, open(AUDIO_PATH, 'rb') as audio:
            await bot.send_photo(chat_id=chat_id, photo=photo, caption=caption, parse_mode="HTML")
            await bot.send_audio(chat_id=chat_id, audio=audio, title="Новости Костаная")
    else:
        with open(AUDIO_PATH, 'rb') as audio:
            await bot.send_audio(chat_id=chat_id, audio=audio, caption=caption, parse_mode="HTML")
            
    print("🚀 Подкаст с обложкой успешно выгружен в Telegram!")

if __name__ == "__main__":
    asyncio.run(send_podcast_package())
