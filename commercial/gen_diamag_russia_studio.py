import sys
import os
import time
import asyncio
import edge_tts

BASE_DIR = os.path.expanduser("~/AntiVavilon")
RADIO_DIR = os.path.join(BASE_DIR, "media/radio")
PLAYLIST_PATH = os.path.join(RADIO_DIR, "playlist.m3u")
VOICE = "ru-RU-DmitryNeural"

async def generate_speech(text, output_file):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(output_file)

if __name__ == '__main__':
    text = sys.argv[1] if len(sys.argv) > 1 else "Промо-макет вещательного узла."

    timestamp = int(time.time())
    file_name = f"ad_custom_{timestamp}.mp3"
    raw_wav = os.path.join(BASE_DIR, f"temp_{timestamp}.mp3")
    final_mp3 = os.path.join(RADIO_DIR, file_name)

    # Синтез
    asyncio.run(generate_speech(text, raw_wav))

    # Обработка FFmpeg
    os.system(f'ffmpeg -y -i "{raw_wav}" -af "highpass=f=80,compand=0.3|0.8:1|-70/-70|-60/-20|-14/-10|0/-3:6:0:-90:0.2" -ar 44100 -b:a 192k "{final_mp3}" >/dev/null 2>&1')

    if os.path.exists(raw_wav):
        os.remove(raw_wav)

    # Добавление в плейлист
    if os.path.exists(RADIO_DIR):
        with open(PLAYLIST_PATH, "a", encoding="utf-8") as f:
            f.write(f"./{file_name}\n")

    print(f"✅ Готово: {final_mp3}")
