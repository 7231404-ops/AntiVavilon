import asyncio
import os
import edge_tts
import subprocess

SCENE = [
    ("taz_01.mp3", "В эфире экстренный выпуск сатирического агентства ТАЗ — Тазик уполномочен заявить! У микрофона Суверенный Инженер.", "ru-RU-DmitryNeural"),
    ("taz_02.mp3", "Сәлеметсіздер ме, құрметті тыңдармандар! В студии Айгүл. Басты жаңалық: в одном из кабинетов МОРГа обнаружен отчет, который согласовывали 47 дней!", "kk-KZ-AigulNeural"),
    ("taz_03.mp3", "Коллеги, сенсации нет. Наш скрипт автоматизации за ноль целых две десятых секунды уже всё посчитал, закрыл смету и отправил всех пить чай с баурсаками.", "ru-RU-DmitryNeural"),
    ("taz_04.mp3", "Міне, нағыз АнтиВавилон жұмысы! ТАЗ уполномочен заявить: не тратьте нервы на бюрократию, слушайте Радио-102!", "kk-KZ-AigulNeural")
]

async def build_taz_show():
    os.makedirs("media/radio", exist_ok=True)
    temp_files = []
    print("\n🎭 Запись радио-спектакля «ТАЗ уполномочен заявить»...")
    
    for filename, text, voice in SCENE:
        path = os.path.join("media/radio", filename)
        comm = edge_tts.Communicate(text, voice)
        await comm.save(path)
        temp_files.append(path)
        print(f" • Записана реплика: {filename}")

    # Сведение в единый радио-спектакль
    with open("media/radio/taz_concat.txt", "w", encoding="utf-8") as f:
        for tf in temp_files:
            f.write(f"file '{os.path.abspath(tf)}'\n")

    out_show = os.path.abspath("media/radio/show_taz_release.mp3")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "media/radio/taz_concat.txt", "-c:a", "libmp3lame", "-b:a", "192k", out_show], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"\n✅ Шоу «ТАЗ уполномочен заявить» готово и отправлено в эфир: {out_show}\n")

if __name__ == "__main__":
    asyncio.run(build_taz_show())
