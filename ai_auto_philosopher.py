import os
import time
import random
import asyncio
import edge_tts

BASE_DIR = os.path.expanduser('~/AntiVavilon/media/radio/intros')
TEMP_DIR = os.path.expanduser('~/AntiVavilon/media/tmp')
os.makedirs(BASE_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

# Новые глубокие сценарии на стыке Микомистицизма, Физики и Живого Языка Суржика
CHARACTERS = [
    {
        "name": "Звуковой Камертон (Музыка-Медицина)",
        "voice": "ru-RU-SvetlanaNeural", "rate": "-4%", "pitch": "-1Hz",
        "topics": [
            "Музыка — це не развлечение, це живая медицина. Звук на 432 Герца цепляет ту самую застрявшую внутри боль, которую ты годами в себе носил, и аккуратно вытаскивает её наружу.",
            "Когда отзывается душа на звук — це не случайность. Це резонанс! Настрой свой внутренний камертон, сбрось декорации и слушай, как меняется реальность."
        ]
    },
    {
        "name": "Фотон (Медицина Звука)",
        "voice": "ru-RU-SvetlanaNeural", "rate": "+4%", "pitch": "+2Hz",
        "topics": [
            "Музыка — це не просто забава чи красивый звук. Це чистая вибрация и медицина! Как камертон ударишь — так твоя застрявшая боль наружу и выходит, шоб исцелиться.",
            "Звук работает как растения-учителя. Он тебя за уши из бытовой суеты вытаскивает и подтягивает к той частоте, где высшее слышно!"
        ]
    },
    {
        "name": "Барон фон Диван (Шоу Масок)",
        "voice": "ru-RU-DmitryNeural", "rate": "-10%", "pitch": "-7Hz",
        "topics": [
            "Целый день держишь эти декорации, рассказываешь всем шо 'всё нормально', а к вечеру пустой, будто вагоны разгружал! Сбрось маску, послушай эфир, дай душе отдохнуть.",
            "Правду держать не надо, она сама держится! А вот брехню бытовую надо постоянно в голове носить. Откинь лишнее, живи проще."
        ]
    },
    {
        "name": "Энтропия (Скрижаль Драконов)",
        "voice": "ru-RU-DmitryNeural", "rate": "-6%", "pitch": "-4Hz",
        "topics": [
            "Драконы никуда не ушли, они просто в дух грибов и в древние знаки переплавились. А мы тут на Территории Смыслов их заветы в эфир собираем!",
            "Вселенная помнит всё. Уроборос свой хвост держит, а мы держим баланс между хаосом и смыслом."
        ]
    }
]

INTRO_PATTERNS = [
    "В эфире Территория Смыслов AntiVavilon! Говорит {name}.",
    "Прерываем вавилонский шум. На связи {name}.",
    "Слушай тишину и вибрацию. С вами {name}."
]

OUTRO_PATTERNS = [
    "Включай внутренний камертон. Пускаем сакральный звук!",
    "Не держи декорации, будь собой. Слушаем музыку дальше!",
    "Дорога проложена. Никого не оставляем одного!"
]


def publish_to_telegram(text, char_name):
    # Метод кросс-постинга в текстовый канал
    log_path = os.path.expanduser('~/AntiVavilon/crosspost.log')
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M')}] {char_name}: {text}\n")

async def build_auto_episode():
    char = random.choice(CHARACTERS)
    topic = random.choice(char["topics"])
    intro = random.choice(INTRO_PATTERNS).format(name=char["name"])
    outro = random.choice(OUTRO_PATTERNS)

    full_text = f"{intro} {topic} {outro}"
    timestamp = int(time.time())

    raw_speech = os.path.join(TEMP_DIR, f"raw_auto_{timestamp}.mp3")
    final_file = os.path.join(BASE_DIR, f"talkshow_deep_{timestamp}.mp3")

    
    # [A18 CROSSPOST WRITER]
    log_path = os.path.expanduser('~/AntiVavilon/crosspost.log')
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {char['name']}: {full_text}\n")

    print(f"[🧠 MYCOMYSTICISM SURZHIK] {char['name']}: {topic[:40]}...")

    communicate = edge_tts.Communicate(full_text, char["voice"], rate=char["rate"], pitch=char["pitch"])
    await communicate.save(raw_speech)

    os.system(f'ffmpeg -threads 2 -hide_banner -loglevel error -i "{raw_speech}" -af "compand=points=-80/-80|-45/-25|-20/-10|0/0,loudnorm=I=-14:TP=-1.5" "{final_file}" -y')

    if os.path.exists(raw_speech):
        os.remove(raw_speech)

    print(f"[✓ MANIFESTO SHOW] Смысловой монолог записан: {os.path.basename(final_file)}")

if __name__ == '__main__':
    asyncio.run(build_auto_episode())
