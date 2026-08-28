import os
import time
import asyncio
from telegram import Bot
from telegram.request import HTTPXRequest

BASE_DIR = os.path.expanduser('~/AntiVavilon')
LOG_PATH = os.path.join(BASE_DIR, 'crosspost.log')
TOKENS_PATH = os.path.join(BASE_DIR, 'tokens.txt')
POS_PATH = os.path.join(BASE_DIR, '.poster_pos')
CHAT_ID_PATH = os.path.join(BASE_DIR, 'admin_chat.id')
SHORTS_DIR = os.path.join(BASE_DIR, 'shorts_output')

def get_token():
    if os.path.exists(TOKENS_PATH):
        with open(TOKENS_PATH, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and ':' in line:
                    return line
    return None

def get_chat_id():
    if os.path.exists(CHAT_ID_PATH):
        with open(CHAT_ID_PATH, 'r', encoding='utf-8') as f:
            return f.read().strip()
    return None

async def post_new_entries():
    token = get_token()
    chat_id = get_chat_id()

    if not token or not chat_id or not os.path.exists(LOG_PATH):
        print("[!] Ошибка: Не найден token, admin_chat.id или crosspost.log")
        return

    # Правильный HTTPXRequest с увеличенными таймаутами для v20+
    request = HTTPXRequest(read_timeout=120, write_timeout=120, connect_timeout=60)
    bot = Bot(token=token, request=request)

    last_pos = 0
    if os.path.exists(POS_PATH):
        with open(POS_PATH, 'r') as f:
            try:
                last_pos = int(f.read().strip())
            except:
                last_pos = 0

    with open(LOG_PATH, 'r', encoding='utf-8') as f:
        f.seek(last_pos)
        lines = f.readlines()
        new_pos = f.tell()

    if not lines:
        return

    for line in lines:
        line = line.strip()
        if not line or "]" not in line:
            continue

        try:
            parts = line.split("] ", 1)
            char_and_text = parts[1].split(": ", 1)
            char_name = char_and_text[0]
            text_body = char_and_text[1]

            post_text = (
                f"🎙 <b>ТЕРРИТОРИЯ СМЫСЛОВ | ANTI-VAVILON</b>\n"
                f"👤 <i>Вещает: {char_name}</i>\n\n"
                f"{text_body}\n\n"
                f"📻 <i>102.0 FM — Прямой эфир в ротации</i>\n"
                f"#ТерриторияСмыслов #AntiVavilon #Суржик #A18Core"
            )

            await bot.send_message(chat_id=chat_id, text=post_text, parse_mode="HTML")

            # Если есть сгенерированный Shorts — отправляем и чистим
            if os.path.exists(SHORTS_DIR):
                videos = [os.path.join(SHORTS_DIR, v) for v in os.listdir(SHORTS_DIR) if v.endswith('.mp4')]
                if videos:
                    latest_video = max(videos, key=os.path.getmtime)
                    with open(latest_video, 'rb') as video_file:
                        await bot.send_video(
                            chat_id=chat_id,
                            video=video_file,
                            caption=f"🎬 Shorts от {char_name}",
                            read_timeout=120,
                            write_timeout=120
                        )
                    os.remove(latest_video)
                    print(f"[✓ VIDEO SENT] Ролик {os.path.basename(latest_video)} отправлен и удален.")

            print(f"[✓ AUTOPOST] Опубликован пост от {char_name}")
            await asyncio.sleep(2)
        except Exception as err:
            print(f"[!] Ошибка отправки в {chat_id}: {err}")
            break

    with open(POS_PATH, 'w') as f:
        f.write(str(new_pos))

if __name__ == '__main__':
    asyncio.run(post_new_entries())
