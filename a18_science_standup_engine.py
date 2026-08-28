import asyncio
import os
import subprocess
import edge_tts

SKETCH = [
    ("st_01.mp3", "В эфире Радио-102 шоу «Веселая наука без скуки»! Сегодня Иван-Дурак, Алдар-Көсе и Молекула спорят о законах физики!", "ru-RU-SvetlanaNeural"),
    ("st_02.mp3", "Ой, ағайын! Бастайық! Вот сидят ученые в кабинетах, формулы пишут. А я, Алдар-Көсе, без всяких формул знаю: тепло всегда идет от горячего чая к остывающему баурсаку!", "kk-KZ-DauletNeural"),
    ("st_03.mp3", "Верно говоришь, Алдар! Это ж второе начало термодинамики! Энтропия, понимаешь! Если солярку в бак не зальешь — локомотив сам по щучьему велению не поедет!", "ru-RU-DmitryNeural"),
    ("st_04.mp3", "Привет, мальчики! Я — Молекула углеводорода из депо Mustang Костанай! В цилиндре дизеля меня сжимают под давлением сорок атмосфер, я вспыхиваю и толкаю поршень силой в тысячу килоджоулей!", "ru-RU-SvetlanaNeural"),
    ("st_05.mp3", "Міне, ғылым деген осы! Физика мен химия — бұл керемет күш! Слушайте научный стендап на Радио-102!", "kk-KZ-DauletNeural")
]

async def run_standup():
    os.makedirs("media/radio/temp_standup", exist_ok=True)
    temp_files = []
    print("\n🎭 Запись научного стендапа (Алдар-Көсе, Иван-Дурак, Молекула)...")
    
    for filename, text, voice in SKETCH:
        path = os.path.join("media/radio/temp_standup", filename)
        comm = edge_tts.Communicate(text, voice)
        await comm.save(path)
        temp_files.append(path)
        print(f" • Голос [{voice.split('-')[-1].replace('Neural','')}]: «{text[:50]}...»")

    # Склейка скетча
    concat_txt = "media/radio/temp_standup/concat.txt"
    with open(concat_txt, "w", encoding="utf-8") as f:
        for tf in temp_files:
            f.write(f"file '{os.path.abspath(tf)}'\n")

    out_file = os.path.abspath("media/radio/03_НАУЧНЫЙ_СТЕНДАП_Алдар_Иван_Молекула.mp3")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c:a", "libmp3lame", "-b:a", "192k", out_file], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"\n✅ Научный стендап-выпуск готов и добавлен в ротацию:")
    print(f"👉 {out_file}\n")

if __name__ == "__main__":
    asyncio.run(run_standup())
