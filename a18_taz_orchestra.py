import asyncio
import os
import glob
import edge_tts
import subprocess

SCENE = [
    ("act_01.mp3", "Внимание! В эфире Радио-102 сатирический радиотеатр «Тазик уполномочен заявить»! Выпуск: Операция Скрытый резерв.", "ru-RU-SvetlanaNeural"),
    ("act_02.mp3", "Сәлеметсіздер ме! Студияда Айгүл. Срочная новость из депо: ревизоры три недели искали потерянную цистерну с соляркой!", "kk-KZ-AigulNeural"),
    ("act_03.mp3", "Қайырлы күн, әріптестер! Говорит машинист Дәулет из ТЧЭ-20. Да цистерна на третьем запасном пути стояла, её просто в бумажном журнале забыли отметить!", "kk-KZ-DauletNeural"),
    ("act_04.mp3", "Коллеги, пока комиссия писала три тома объяснительных, датчики A18 по закрытому реестру за секунду сверили баланс и закрыли накладную. Пейте чай спокойно.", "ru-RU-DmitryNeural"),
    ("act_05.mp3", "Міне, нағыз шеберлік! ТАЗ уполномочен заявить: доверяйте алгоритмам, берегите людей и оставайтесь на волне Радио-102!", "kk-KZ-AigulNeural")
]

async def build_orchestra_show():
    os.makedirs("media/radio/temp", exist_ok=True)
    temp_voice_files = []
    print("\n🎭 Запись реплик труппы (4 актёра)...")
    
    for filename, text, voice in SCENE:
        path = os.path.join("media/radio/temp", filename)
        comm = edge_tts.Communicate(text, voice)
        await comm.save(path)
        temp_voice_files.append(path)
        actor = voice.split('-')[-1].replace('Neural', '')
        print(f" • {actor}: «{text[:60]}...»")

    # 1. Склейка голосов в единую дорожку
    with open("media/radio/temp/voices_concat.txt", "w", encoding="utf-8") as f:
        for tf in temp_voice_files:
            f.write(f"file '{os.path.abspath(tf)}'\n")

    voice_track = os.path.abspath("media/radio/temp/taz_voices_full.mp3")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "media/radio/temp/voices_concat.txt", "-c:a", "libmp3lame", "-b:a", "192k", voice_track], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # 2. Поиск музыки для подложки
    bg_music = next((f for f in glob.glob("music/*.mp3") + glob.glob("music/*.wav") if os.path.exists(f)), None)
    out_master = os.path.abspath("media/radio/show_taz_orchestra_master.mp3")

    # 3. Сведение голоса и фоновой музыки (Audio Ducking)
    if bg_music:
        print(f"🎼 Наложение оркестровой подложки: {os.path.basename(bg_music)}...")
        cmd = [
            "ffmpeg", "-y",
            "-i", voice_track,
            "-stream_loop", "-1", "-i", os.path.abspath(bg_music),
            "-filter_complex", "[1:a]volume=0.18[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[outa]",
            "-map", "[outa]",
            "-c:a", "libmp3lame", "-b:a", "192k",
            out_master
        ]
    else:
        cmd = ["ffmpeg", "-y", "-i", voice_track, "-c:a", "libmp3lame", "-b:a", "192k", out_master]

    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"\n✅ Мастер-трек спектакля с оркестром готов:")
    print(f"👉 {out_master}\n")

if __name__ == "__main__":
    asyncio.run(build_orchestra_show())
