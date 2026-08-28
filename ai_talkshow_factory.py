import os
import time
import random
import asyncio
import edge_tts
from datetime import datetime

BASE_DIR = os.path.expanduser('~/AntiVavilon/media/radio/intros')
TEMP_DIR = os.path.expanduser('~/AntiVavilon/media/tmp')
os.makedirs(BASE_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

# Принудительная фиксация часового пояса
os.environ['TZ'] = 'Asia/Qostanay'
try:
    time.tzset()
except AttributeError:
    pass

def get_radio_time_phrase():
    now = datetime.now()
    hour = now.hour
    minute = now.minute

    # Формируем естественную радио-фразу вместо точных минут
    if minute < 15:
        return f"начало {hour + 1 if hour < 23 else 0}-го"
    elif 15 <= minute < 45:
        return f"середина {hour}-го часа"
    else:
        return f"скоро {hour + 1 if hour < 23 else 0}:00"

async def build_talkshow_episode():
    now = datetime.now()
    hour_str = now.strftime("%H:00")
    time_phrase = get_radio_time_phrase()

    DIALOGUES = [
        [
            {"speaker": "Алекс", "voice": "ru-RU-DmitryNeural", "rate": "+8%", "pitch": "-1Hz", "text": f"На AntiVavilon {time_phrase}. Алекс и София с вами в эфире!"},
            {"speaker": "София", "voice": "ru-RU-SvetlanaNeural", "rate": "+10%", "pitch": "+2Hz", "text": "Держим ритм и слушаем свежий вокал, погнали!"}
        ],
        [
            {"speaker": "София", "voice": "ru-RU-SvetlanaNeural", "rate": "+5%", "pitch": "+3Hz", "text": f"В Костанае {time_phrase}. Алекс, что у нас дальше в сете?"},
            {"speaker": "Алекс", "voice": "ru-RU-DmitryNeural", "rate": "+10%", "pitch": "+0Hz", "text": "А дальше — заряженный трек от наших нейросетей!"}
        ],
        [
            {"speaker": "Алекс", "voice": "ru-RU-DmitryNeural", "rate": "+5%", "pitch": "-2Hz", "text": f"Около {hour_str} на наших часах. Градус настроения растет!"},
            {"speaker": "София", "voice": "ru-RU-SvetlanaNeural", "rate": "+12%", "pitch": "+1Hz", "text": "Включаем следующий трек без лишних слов!"}
        ]
    ]

    dialogue = random.choice(DIALOGUES)
    timestamp = int(time.time())
    part_files = []

    print(f"[🎙 TALK-SHOW] Запись радио-блока ({time_phrase})...")

    for idx, line in enumerate(dialogue):
        part_path = os.path.join(TEMP_DIR, f"part_{timestamp}_{idx}.mp3")
        communicate = edge_tts.Communicate(line["text"], line["voice"], rate=line["rate"], pitch=line["pitch"])
        await communicate.save(part_path)
        part_files.append(part_path)

    raw_speech = os.path.join(TEMP_DIR, f"raw_{timestamp}.mp3")
    final_file = os.path.join(BASE_DIR, f"talkshow_{timestamp}.mp3")
    concat_list = os.path.join(TEMP_DIR, f"list_{timestamp}.txt")

    with open(concat_list, 'w', encoding='utf-8') as f:
        for pf in part_files:
            f.write(f"file '{pf}'\n")

    os.system(f'ffmpeg -hide_banner -loglevel error -f concat -safe 0 -i "{concat_list}" -c copy "{raw_speech}"')
    os.system(f'ffmpeg -hide_banner -loglevel error -i "{raw_speech}" -af "compand=points=-80/-80|-45/-25|-20/-10|0/0,loudnorm=I=-14:TP=-1.5" "{final_file}" -y')

    for pf in part_files:
        if os.path.exists(pf): os.remove(pf)
    if os.path.exists(concat_list): os.remove(concat_list)
    if os.path.exists(raw_speech): os.remove(raw_speech)

    print(f"[✓ FM-SHOW] Сформирован разговорный блок: {os.path.basename(final_file)}")

if __name__ == '__main__':
    asyncio.run(build_talkshow_episode())
