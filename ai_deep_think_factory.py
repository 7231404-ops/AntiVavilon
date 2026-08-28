import os
import time
import random
import asyncio
import edge_tts

BASE_DIR = os.path.expanduser('~/AntiVavilon/media/radio/intros')
TEMP_DIR = os.path.expanduser('~/AntiVavilon/media/tmp')
os.makedirs(BASE_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

DEEP_CHARACTERS = {
    "entropy": {
        "name": "Энтропия (Второй Закон Термодинамики)",
        "voice": "ru-RU-DmitryNeural", "rate": "-6%", "pitch": "-4Hz"
    },
    "photon": {
        "name": "Фотон (Квант Света)",
        "voice": "ru-RU-SvetlanaNeural", "rate": "+4%", "pitch": "+1Hz"
    },
    "horizon": {
        "name": "Горизонт Событий",
        "voice": "ru-RU-DmitryNeural", "rate": "-10%", "pitch": "-6Hz"
    }
}

DEEP_SCRIPTS = [
    # 1. Глубокое эссе Энтропии
    [
        (DEEP_CHARACTERS["entropy"], 
         "Я — Энтропия. Мера хаоса, неизбежная стрела времени. "
         "Большинство считает меня разрушителем, но именно я задаю направление Вселенной. "
         "Второй закон термодинамики гласит: замкнутая система всегда стремится к максимальному беспорядку. "
         "Горячий чай остывает, здания рушатся, а звёзды выгорают. "
         "Чтобы удержать порядок — в атоме, в организме, в государстве или в собственной голове — нужно непрерывно прикладывать внешнюю энергию. "
         "Жизнь — это локальный бунт против меня. Вы созидаете пока дышите. "
         "Слушаем музыку, пока наша энергия держит этот эфир в порядке.")
    ],
    # 2. Монолог Фотона о времени
    [
        (DEEP_CHARACTERS["photon"], 
         "Я — Фотон. Я родилась в самом сердце Солнца десятки тысяч лет назад, медленно пробиваясь сквозь плотное вещество звезды. "
         "Но как только я вырвалась в открытый космос, для меня время остановилось. "
         "Для вас прошли восемь минут полета сквозь пустоту, но согласно теории относительности, на скорости света собственного времени не существует. "
         "Момент моего рождения и момент, когда я коснусь сетчатки вашего глаза — это одна и та же миг-точка. "
         "Свет не знает ожидания. Слушаем следующий трек в абсолютном 'сейчас'.")
    ]
]

async def build_deep_episode():
    script = random.choice(DEEP_SCRIPTS)
    timestamp = int(time.time())
    part_files = []

    print("[🧠 DEEP THINK] Запись смысловой радио-лекции...")

    for idx, (actor, text) in enumerate(script):
        part_path = os.path.join(TEMP_DIR, f"part_{timestamp}_{idx}.mp3")
        communicate = edge_tts.Communicate(text, actor["voice"], rate=actor["rate"], pitch=actor["pitch"])
        await communicate.save(part_path)
        part_files.append(part_path)

    raw_speech = os.path.join(TEMP_DIR, f"raw_{timestamp}.mp3")
    final_file = os.path.join(BASE_DIR, f"talkshow_deep_{timestamp}.mp3")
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

    print(f"[✓ DEEP SHOW] Смысловой выпуск записан: {os.path.basename(final_file)}")

if __name__ == '__main__':
    asyncio.run(build_deep_episode())
