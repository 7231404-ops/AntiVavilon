#!/usr/bin/env python3
import os
import asyncio
from datetime import datetime

BASE_DIR = "/data/data/com.termux/files/home/AntiVavilon"
MEDIA_DIR = f"{BASE_DIR}/media"
TMP_DIR = f"{BASE_DIR}/data/tmp"
os.makedirs(TMP_DIR, exist_ok=True)
os.makedirs(MEDIA_DIR, exist_ok=True)

async def synth_voice(text, voice, out_name):
    tmp_path = f"{TMP_DIR}/{out_name}"
    try:
        import edge_tts
        comm = edge_tts.Communicate(text, voice)
        await comm.save(tmp_path)
        if os.path.exists(tmp_path) and os.path.getsize(tmp_path) > 500:
            with open(tmp_path, 'rb') as f:
                data = f.read()
            for b in [BASE_DIR, MEDIA_DIR]:
                p = os.path.join(b, out_name)
                with open(p, 'wb') as dst:
                    dst.write(data)
            print(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ Готово: {out_name} ({len(data)} байт)")
            return data
    except Exception as e:
        print(f"⚠️ Ошибка синтеза {out_name}: {e}")
    return b""

async def build_station_content():
    print("🎙 Генерация контента радиохолдинга «ТЮБИТЕЙКА»...")

    # 1. ТОК-ШОУ / ПОДКАСТ (Диалог двух ведущих)
    dialogue = [
        ("Ассалаумағалейкум, тыңдармандар! Бұл Түбетейка подкасты. Бүгін біз заманауи технологиялар мен нағыз өмір жайлы сөйлесеміз.", "kk-KZ-DauletNeural"),
        ("И тебе здоровеньки булы, Ерлан! Кароче, сижу я вчера в гараже, смотрю — соседи серваки какие-то арендуют по бешеным бабкам, а у нас в Костанае всё в одном телефоне крутится. Красота же!", "ru-RU-DmitryNeural"),
        ("Дұрыс айтасың, Петрович! Автономия деген — нағыз еркіндік. Жүйе өзі жұмыс істейді, табыс әкеледі, ал адам өз шаруасымен айналысады.", "kk-KZ-DauletNeural"),
        ("Отож! Меньше слов — больше дела. Слухайте Тюбитейку, заряжайтесь и не ведитесь на вавилонские сказки!", "ru-RU-DmitryNeural")
    ]
    pod_bytes = bytearray()
    for i, (txt, v) in enumerate(dialogue):
        f_name = f"pod_part_{i}.mp3"
        part = await synth_voice(txt, v, f_name)
        pod_bytes.extend(part)
    if pod_bytes:
        for b in [BASE_DIR, MEDIA_DIR]:
            with open(os.path.join(b, "01_podcast_tubeteika.mp3"), 'wb') as dst:
                dst.write(pod_bytes)

    # 2. СТЕНДАП-МИНУТКА
    standup_text = (
        "Здорово, Костанай! Слухайте прикол. Захожу я давеча на базар за мясом. Продавец мне говорит: "
        "брат, бери казы, свежее, нейросеть вырастила! Я говорю: ты шо, с дуба рухнул? Какая нейросеть? "
        "А он показывает смартфон, а там у него бот A18 в Termux учет баранов ведет и платежи на Kaspi принимает! "
        "Вот вам и цифровизация по-нашему! Тюбитейку на лоб натянул и бизнес попер!"
    )
    await synth_voice(standup_text, "ru-RU-DmitryNeural", "02_standup_kostanay.mp3")

    # 3. РЕКЛАМНЫЙ БЛОК A18
    ads_text = (
        "Внимание предпринимателям! Надоело платить за подписки и аренду чужих серверов? "
        "Автономный комплекс A18 Anti-Babylon превращает любой Android-смартфон в полноценную CRM, "
        "бот-воронку и платежный шлюз Kaspi. Окупаемость 14 дней. "
        "Оставляйте заявку в боте и забирайте независимость прямо сейчас!"
    )
    await synth_voice(ads_text, "ru-RU-DmitryNeural", "04_ads_a18_kaspi.mp3")

if __name__ == "__main__":
    asyncio.run(build_station_content())
