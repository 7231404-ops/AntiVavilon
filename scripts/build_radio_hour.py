#!/usr/bin/env python3
import os, sys, time, random, subprocess, shutil
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).resolve().parent.parent
CONTENT = BASE / "content"
MUSIC_DIR = CONTENT / "music" / "hits"
ADS_DIR = CONTENT / "ads"
JINGLES_DIR = CONTENT / "jingles"
DJ_DIR = JINGLES_DIR / "dj"
NEWS_MP3 = CONTENT / "audio" / "03_news_kostanay_ru.mp3"
TEMP_DIR = BASE / "media_pipeline" / "temp" / "hour"
OUTPUT_MP3 = CONTENT / "audio" / "03_radio_client_ru.mp3"
RADIO_MP3 = CONTENT / "radio" / "03_radio_client_ru.mp3"
BACKUP_MP3 = CONTENT / "radio" / "backup_hour.mp3"

TEMP_DIR.mkdir(parents=True, exist_ok=True)
MUSIC_LEN = 210
AD_LEN = 30
FADE = 0.3


def trim_audio(src, dst, duration, fade=FADE):
    try:
        actual = float(subprocess.check_output(
            f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{src}"',
            shell=True
        ).decode().strip())
    except Exception:
        actual = duration
    target = min(duration, actual)
    fade_start = max(0, target - fade)
    cmd = (
        f'nice -n 15 ffmpeg -y -nostats -threads 1 -i "{src}" -t {target} '
        f'-af "silenceremove=start_periods=1:start_duration=0.1:start_threshold=-45dB:stop_periods=1:stop_duration=0.1:stop_threshold=-45dB,'
        f'loudnorm=I=-16:TP=-1.5:LRA=11,'
        f'afade=t=in:st=0:d={fade},afade=t=out:st={fade_start}:d={fade}" '
        f'-ar 44100 -ac 2 -b:a 128k "{dst}" -loglevel error'
    )
    subprocess.run(cmd, shell=True, check=True)
    time.sleep(0.2)


def normalize_audio(src, dst):
    cmd = (
        f'nice -n 15 ffmpeg -y -nostats -threads 1 -i "{src}" '
        f'-af "silenceremove=start_periods=1:start_duration=0.1:start_threshold=-45dB:stop_periods=1:stop_duration=0.1:stop_threshold=-45dB,'
        f'loudnorm=I=-16:TP=-1.5:LRA=11" '
        f'-ar 44100 -ac 2 -b:a 128k "{dst}" -loglevel error'
    )
    subprocess.run(cmd, shell=True, check=True)
    time.sleep(0.2)


def concat_all(files, output):
    list_file = TEMP_DIR / "concat_list.txt"
    with open(list_file, "w", encoding="utf-8") as f:
        for file in files:
            f.write(f"file '{file}'\n")
    cmd = (
        f'nice -n 15 ffmpeg -y -nostats -threads 1 -f concat -safe 0 -i "{list_file}" '
        f'-af "aresample=async=1000" -ar 44100 -ac 2 -b:a 128k "{output}" -loglevel error'
    )
    subprocess.run(cmd, shell=True, check=True)
    list_file.unlink(missing_ok=True)


def get_ads_for_hour():
    hour = datetime.now().hour
    if 5 <= hour < 12:
        subdir = "morning"
    elif 12 <= hour < 18:
        subdir = "day"
    else:
        subdir = "evening"
    time_dir = ADS_DIR / subdir
    ads = sorted(time_dir.glob("*.mp3")) if time_dir.exists() else []
    if not ads:
        ads = sorted(ADS_DIR.glob("*.mp3"))
    return ads, subdir



def generate_kostanay_time_signal():
    try:
        from gtts import gTTS
        hour = datetime.now().hour
        hours_ru = {
            0: "ноль", 1: "один", 2: "два", 3: "три", 4: "четыре",
            5: "пять", 6: "шесть", 7: "семь", 8: "восемь", 9: "девять",
            10: "десять", 11: "одиннадцать", 12: "двенадцать",
            13: "тринадцать", 14: "четырнадцать", 15: "пятнадцать",
            16: "шестнадцать", 17: "семнадцать", 18: "восемнадцать",
            19: "девятнадцать", 20: "двадцать", 21: "двадцать один",
            22: "двадцать два", 23: "двадцать три"
        }
        word = hours_ru.get(hour, str(hour))
        suffix = "час" if hour in [1, 21] else ("часа" if hour in [2, 3, 4, 22, 23] else "часов")
        phrase = f"Внимание, узел Анти-Вавилон. Время в Костанае: {word} {suffix} ровно. Канон матрицы активен."
        
        target_path = JINGLES_DIR / "time_signal.mp3"
        tmp_raw = TEMP_DIR / "raw_time.mp3"
        
        tts = gTTS(text=phrase, lang='ru', slow=False)
        tts.save(str(tmp_raw))
        
        cmd = f'nice -n 15 ffmpeg -y -nostats -threads 1 -i "{tmp_raw}" -ar 44100 -ac 2 -b:a 128k "{target_path}" -loglevel error'
        subprocess.run(cmd, shell=True, check=True)
        tmp_raw.unlink(missing_ok=True)
        print(f"[✓] Синтезировано время Костаная: {phrase}")
    except Exception as e:
        print(f"[!] Ошибка TTS Костаная (используем дефолтный time_signal): {e}")

def build_hour():
    print(f"[*] Сборка часа: {datetime.now().strftime('%H:%M:%S')}")
    music = sorted(MUSIC_DIR.glob("*.mp3"))
    ads, ad_slot = get_ads_for_hour()
    dj = sorted(DJ_DIR.glob("*.mp3"))

    if len(music) < 8:
        raise Exception(f"Мало музыки: {len(music)} треков в {MUSIC_DIR}")
    if not NEWS_MP3.exists():
        raise Exception(f"Нет новостей: {NEWS_MP3}")

    print(f"[*] Реклама: {len(ads)} роликов (слот: {ad_slot})")
    print(f"[*] DJ-фраз: {len(dj)}")

    hour_music = random.sample(music, min(len(music), 12))
    hour_ads = random.sample(ads, min(len(ads), 4)) if ads else []

    def dj_phrase(name_part):
        for f in dj:
            if name_part in f.name:
                return f
        return None

    schedule = []
    def add(file, duration=0):
        if file and file.exists():
            schedule.append((file, duration))

    generate_kostanay_time_signal()
    # Начало: точное время Костаная + позывной + DJ + новости
    add(JINGLES_DIR / "time_signal.mp3")
    add(JINGLES_DIR / "station_id.mp3")
    add(dj_phrase("dj_04_news_time") or (JINGLES_DIR / "news_intro.mp3"))
    add(NEWS_MP3)

    # Переход к музыке
    add(dj_phrase("dj_01_continue"))

    # Музыка 1-3
    for i in range(3):
        if i < len(hour_music):
            add(hour_music[i], MUSIC_LEN)
    add(dj_phrase("dj_10_next_track"))

    # Реклама 1
    if hour_ads:
        add(dj_phrase("dj_05_ad_break") or (JINGLES_DIR / "ad_intro.mp3"))
        for ad in hour_ads[:2]:
            add(ad, AD_LEN)
        add(dj_phrase("dj_06_back_after_ad"))

    # Музыка 4-5
    for i in range(3, 5):
        if i < len(hour_music):
            add(hour_music[i], MUSIC_LEN)

    # Позывной + DJ + реклама
    add(JINGLES_DIR / "station_id.mp3")
    add(dj_phrase("dj_03_wave"))
    if len(hour_ads) >= 3:
        add(hour_ads[2], AD_LEN)

    # Музыка 6-9
    for i in range(5, 9):
        if i < len(hour_music):
            add(hour_music[i], MUSIC_LEN)

    # DJ + сигнал времени
    add(dj_phrase("dj_11_time_check") or (JINGLES_DIR / "time_signal.mp3"))
    add(JINGLES_DIR / "time_signal.mp3")

    # Музыка 10-12
    for i in range(9, 12):
        if i < len(hour_music):
            add(hour_music[i], MUSIC_LEN)

    # Реклама 3
    if len(hour_ads) >= 4:
        add(hour_ads[3], AD_LEN)

    # Финал
    add(dj_phrase("dj_14_thanks"))
    add(JINGLES_DIR / "outro.mp3")

    print(f"[*] Всего частей: {len(schedule)}")

    processed = []
    processed_durations = []
    for i, (file, duration) in enumerate(schedule):
        out_file = TEMP_DIR / f"p_{i:03d}.mp3"
        if duration > 0:
            trim_audio(file, out_file, duration)
        else:
            normalize_audio(file, out_file)
        processed.append(out_file)
        try:
            _d = float(subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", str(out_file)]
            ).decode().strip())
        except Exception:
            _d = float(duration) if duration else 0.0
        processed_durations.append(_d)
        print(f"  [{i+1}/{len(schedule)}] {file.name[:40]:40s} ({duration or 'as-is'}с) [OK]")

    print("[*] Финальная склейка (полная регенерация потока)...")
    concat_all(processed, OUTPUT_MP3)
    for f in processed:
        f.unlink(missing_ok=True)

    RADIO_MP3.parent.mkdir(parents=True, exist_ok=True)
    if RADIO_MP3.exists() or RADIO_MP3.is_symlink():
        RADIO_MP3.unlink()
    RADIO_MP3.symlink_to(OUTPUT_MP3)

    dur_out = subprocess.check_output(
        f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{OUTPUT_MP3}"',
        shell=True
    ).decode().strip()
    mins = int(float(dur_out) // 60)
    secs = int(float(dur_out) % 60)
    kb = OUTPUT_MP3.stat().st_size // 1024
    print(f"[✓] ЭФИР ГОТОВ: {kb} КБ, длительность {mins}:{secs:02d}")

    try:
        # Сохраняем манифест блоков для /info
        try:
            import json as _json
            schedule_blocks = []
            cursor = 0.0
            for _i, _pf in enumerate(processed):
                _dur = processed_durations[_i] if _i < len(processed_durations) else 0.0
                _orig = schedule[_i][0].name if _i < len(schedule) else _pf.name
                _bt, _bn = "jingle", _orig
                if "03_news" in _orig or "news_kostanay" in _orig:
                    _bt, _bn = "news", "📰 Новости и погода"
                elif _orig.startswith("dj_"):
                    _bt, _bn = "dj", "🎙 Ведущий"
                elif _orig.startswith("ad_"):
                    _bt, _bn = "ad", "📢 Реклама"
                elif _orig.startswith(("station_id", "outro", "time_signal")):
                    _bt, _bn = "jingle", "📻 Джингл"
                elif _orig.startswith(("track_", "Over_", "pixabay_", "suno_")):
                    _bt, _bn = "music", "🎵 Музыкальный блок"
                schedule_blocks.append({
                    "start": round(cursor, 2),
                    "end": round(cursor + _dur, 2),
                    "name": _bn,
                    "type": _bt,
                    "file": _orig,
                })
                cursor += _dur
            _sched_path = CONTENT / "audio" / "schedule.json"
            _sched_path.write_text(_json.dumps({
                "generated_at": datetime.now().isoformat(),
                "total_duration": round(cursor, 2),
                "blocks": schedule_blocks,
            }, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"[✓] Манифест: {_sched_path.name} ({len(schedule_blocks)} блоков, {cursor:.1f} сек)")
        except Exception as _e:
            print(f"[!] Манифест не сохранён: {_e}")

        shutil.copy2(OUTPUT_MP3, BACKUP_MP3)
        print(f"[✓] Бэкап: {BACKUP_MP3.name} ({BACKUP_MP3.stat().st_size // 1024} КБ)")
    except Exception as e:
        print(f"[!] Бэкап не создан: {e}")


if __name__ == "__main__":
    try:
        build_hour()
    except Exception as e:
        print(f"[!] Ошибка: {e}")
        sys.exit(1)
