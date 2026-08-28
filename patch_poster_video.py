import os

poster_path = os.path.expanduser('~/AntiVavilon/telegram_autoposter.py')

with open(poster_path, 'r', encoding='utf-8') as f:
    code = f.read()

video_snippet = '''
            # [SHORTS AUTO-ATTACH]
            shorts_dir = os.path.expanduser('~/AntiVavilon/shorts_output')
            if os.path.exists(shorts_dir):
                videos = [os.path.join(shorts_dir, v) for v in os.listdir(shorts_dir) if v.endswith('.mp4')]
                if videos:
                    latest_video = max(videos, key=os.path.getmtime)
                    with open(latest_video, 'rb') as video_file:
                        await bot.send_video(chat_id=chat_id, video=video_file, caption="🎬 Готовый Shorts для публикации!")
'''

if "[SHORTS AUTO-ATTACH]" not in code:
    code = code.replace('print(f"[✓ AUTOPOST]', video_snippet + '\n            print(f"[✓ AUTOPOST]')
    with open(poster_path, 'w', encoding='utf-8') as f:
        f.write(code)
    print("[✓ INTEGRATED] Авто-отправка видео подвязана к публикатору.")
