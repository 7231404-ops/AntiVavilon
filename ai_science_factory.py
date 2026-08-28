import os
import time
import random
import asyncio
import edge_tts

BASE_DIR = os.path.expanduser('~/AntiVavilon/media/radio/intros')
TEMP_DIR = os.path.expanduser('~/AntiVavilon/media/tmp')
os.makedirs(BASE_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

SCIENCE_ACTORS = {
    "photon": {"name": "Фотон", "voice": "ru-RU-SvetlanaNeural", "rate": "+20%", "pitch": "+5Hz"},
    "black_hole": {"name": "Чёрная Нора", "voice": "ru-RU-SvetlanaNeural", "rate": "-15%", "pitch": "-5Hz"},
    "electron": {"name": "Электрон", "voice": "ru-RU-DmitryNeural", "rate": "+15%", "pitch": "+3Hz"},
    "schrodinger_cat": {"name": "Кот Шрёдингера", "voice": "ru-RU-DmitryNeural", "rate": "-5%", "pitch": "-2Hz"}
}

SCIENCE_SCENARIOS = [
    # Стендап Фотона и Электрона
    [
        (SCIENCE_ACTORS["photon"], "Всем привет! Я Фотон. Угадайте, сколько времени занял мой перелёт от Солнца? Для вас — 8 минут, а для меня — 0 секунд! Потому что на скорости света времени НЕТ! Учите физику, медлительные!"),
        (SCIENCE_ACTORS["electron"], "Ой, замолчи, летун! Я вот вообще не знаю, где нахожусь! Гейзенберг запретил мне знать одновременно и скорость, и координаты!")
    ],
    # Драма Черной Норы и Кота Шрёдингера
    [
        (SCIENCE_ACTORS["black_hole"], "Я — Чёрная Дыра. У меня такая масса, что даже свет от меня не улетает. Притягательная я личность, согласитесь..."),
        (SCIENCE_ACTORS["schrodinger_cat"], "А я Кот Шрёдингера. И пока вы не включите следующий трек, я одновременно и запел, и не запел! Включайте скорей!")
    ]
]

async def build_science_show():
    scenario = random.choice(SCIENCE_SCENARIOS)
    timestamp = int(time.time())
    part_files = []

    print("[⚛️ SCIENCE] Запись Квантового Стендапа...")

    for idx, (actor, text) in enumerate(scenario):
        part_path = os.path.join(TEMP_DIR, f"part_{timestamp}_{idx}.mp3")
        communicate = edge_tts.Communicate(text, actor["voice"], rate=actor["rate"], pitch=actor["pitch"])
        await communicate.save(part_path)
        part_files.append(part_path)

    raw_speech = os.path.join(TEMP_DIR, f"raw_{timestamp}.mp3")
    final_file = os.path.join(BASE_DIR, f"talkshow_science_{timestamp}.mp3")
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

    print(f"[✓ SCIENCE SHOW] Научный номер записан: {os.path.basename(final_file)}")

if __name__ == '__main__':
    asyncio.run(build_science_show())
