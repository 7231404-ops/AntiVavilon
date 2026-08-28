import os

poster_path = os.path.expanduser('~/AntiVavilon/telegram_autoposter.py')

with open(poster_path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Увеличиваем read_timeout и write_timeout для Bot
code = code.replace('bot = Bot(token=token)', 'bot = Bot(token=token, read_timeout=120, write_timeout=120)')

# 2. Удаляем видео после успешной отправки
cleanup_code = '''
                    with open(latest_video, 'rb') as video_file:
                        await bot.send_video(chat_id=chat_id, video=video_file, caption="🎬 Готовый Shorts для публикации!", read_timeout=120, write_timeout=120)
                    os.remove(latest_video)
'''

if "os.remove(latest_video)" not in code:
    code = code.replace("await bot.send_video(chat_id=chat_id, video=video_file, caption=\"🎬 Готовый Shorts для публикации!\")", cleanup_code)

with open(poster_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("[✓ TIMEOUT FIXED] Таймауты отправки увеличены до 120 секунд + авто-очистка mp4.")
