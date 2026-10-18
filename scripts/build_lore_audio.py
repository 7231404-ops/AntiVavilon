import time
def sanitize_tts_text(text: str) -> str:
    # Заменяем спецсимволы, ломающие парсер SSML Microsoft
    rep = {
        'e⁻': 'электрон',
        'e-': 'электрон',
        '⁻': '',
        '—': '-',
        '«': '"',
        '»': '"',
        '…': '...',
        '№': 'номер '
    }
    for k, v in rep.items():
        text = text.replace(k, v)
    return text.strip()

#!/usr/bin/env python3
import asyncio
import os
import sys
import json
import hashlib
import subprocess
from pathlib import Path
import edge_tts

TMP_DIR = Path('/data/data/com.termux/files/home/AntiVavilon/tmp/tts')
TMP_DIR.mkdir(parents=True, exist_ok=True)
MASTER_DIR = Path('/data/data/com.termux/files/home/AntiVavilon/memory_of_kostanay/audio/master')
STORIES_DIR = Path('/data/data/com.termux/files/home/AntiVavilon/memory_of_kostanay/db/stories')

MASTER_DIR.mkdir(parents=True, exist_ok=True)

# Голосовые пресеты под архетипы
VOICE_MAP = {
    "НОЛЬ": ("ru-RU-DmitryNeural", "-15Hz", "-10%", 20, 110),
    "Абсолютный Ноль": ("ru-RU-DmitryNeural", "-15Hz", "-10%", 20, 110),
    "ДИСКРИМИНАНТ": ("ru-RU-DmitryNeural", "+10Hz", "+5%", 60, 150),
    "Дискриминант (D)": ("ru-RU-DmitryNeural", "+10Hz", "+5%", 60, 150),
    "ЭЛЕКТРОН": ("ru-RU-SvetlanaNeural", "+20Hz", "+10%", 85, 175),
    "Электрон (e⁻)": ("ru-RU-SvetlanaNeural", "+20Hz", "+10%", 85, 175),
    "Оцинкованный Таз": ("ru-RU-DmitryNeural", "-8Hz", "-5%", 35, 120),
    "Таз": ("ru-RU-DmitryNeural", "-8Hz", "-5%", 35, 120),
    "Иероглиф 永": ("ru-RU-DmitryNeural", "-12Hz", "-5%", 25, 115),
    "Закон Ома": ("ru-RU-DmitryNeural", "+0Hz", "+0%", 55, 140),
    "DEFAULT": ("ru-RU-DmitryNeural", "+0Hz", "+0%", 50, 140)
}

async def synthesize_edge(voice, pitch, rate, text, out_file, retries=10):
    for attempt in range(1, retries + 1):
        try:
            communicate = edge_tts.Communicate(sanitize_tts_text(text), voice, rate=rate, connect_timeout=30, receive_timeout=60)
            await communicate.save(str(out_file))
            if out_file.exists() and out_file.stat().st_size > 1000:
                await asyncio.sleep(2.0)
            return True
        except Exception as err:
            print(f"    [!] Edge-TTS попытка {attempt}/{retries}: сбой ({err}), пауза...")
            await asyncio.sleep(2.0 + attempt * 1.5)
    return False

def synthesize_espeak(pitch, speed, text, out_file, speaker="DEFAULT"):
    wav_path = str(out_file).replace('.mp3', '.wav')
    voice_variant = "ru+m3" if "Таз" in speaker or "Ноль" in speaker else "ru"
    subprocess.run([
        "espeak", "-v", voice_variant,
        "-p", str(pitch),
        "-s", str(speed),
        "-w", wav_path,
        text
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    
    # Если говорит Оцинкованный Таз — накладываем акустику оцинкованного металла
    if "Таз" in speaker:
        af_chain = "aecho=0.8:0.6:15|30:0.4|0.2,equalizer=f=450:t=q:w=1:g=3,equalizer=f=3200:t=q:w=1:g=2"
    else:
        af_chain = "acompressor=threshold=-12dB:ratio=3:attack=5:release=50"
        
    subprocess.run([
        "ffmpeg", "-y", "-i", wav_path,
        "-af", af_chain,
        "-c:a", "libmp3lame", "-b:a", "128k",
        str(out_file)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    if os.path.exists(wav_path):
        os.remove(wav_path)

async def main():
    target_id = sys.argv[1] if len(sys.argv) > 1 else "kst-lore-000011"
    json_path = STORIES_DIR / f"{target_id}.json"
    if not json_path.exists():
        print(f"[-] Файл карточки не найден: {json_path}")
        return

    with open(json_path, "r", encoding="utf-8") as f:
        card = json.load(f)

    print(f"=== СБОРКА АРТЕФАКТА: {target_id} ===")
    print(f"Заголовок: {card.get('title', 'Без названия')}")

    # Извлекаем диалог/реплики
    dialogue = card.get("script") or card.get("dialogue") or []
    if not dialogue:
        # Если диалог сохранен в текстовом виде
        raw_dialogue = card.get("raw_dialogue") or card.get("text") or []
        if isinstance(raw_dialogue, list):
            dialogue = [{"speaker": "DEFAULT", "text": line} for line in raw_dialogue]
        else:
            dialogue = [{"speaker": "DEFAULT", "text": str(raw_dialogue)}]

    print(f"[1/3] Синтез реплик ({len(dialogue)} шт.)...")
    concat_list = []

    for i, item in enumerate(dialogue):
        speaker = item.get("speaker", "DEFAULT")
        text = item.get("text", "")
        preset = VOICE_MAP.get(speaker, VOICE_MAP["DEFAULT"])
        voice, pitch, rate, esp_pitch, esp_speed = preset

        out_file = TMP_DIR / f"{target_id}_part_{i+1}.mp3"
        print(f"  + [{speaker}] Реплика {i+1}...")
        ok = await synthesize_edge(voice, pitch, rate, text, out_file)
        if not ok:
            print(f"    [!] Внимание: повторный круг запроса Edge-TTS для чистой дикции...")
            await asyncio.sleep(3)
            ok = await synthesize_edge(voice, pitch, rate, text, out_file, retries=10)
            if not ok:
                raise RuntimeError(f"Не удалось получить нейросетевой голос для реплики: {text[:30]}")

        concat_list.append(f"file '{out_file}'")
        await asyncio.sleep(0.5)

    list_file = TMP_DIR / f"{target_id}_concat.txt"
    with open(list_file, "w", encoding="utf-8") as f:
        f.write("\n".join(concat_list) + "\n")

    out_master = MASTER_DIR / f"{target_id}.mp3"
    print(f"[2/3] Мастеринг спектакля: {out_master.name}...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(list_file),
        "-filter:a", "volume=1.2",
        "-c:a", "libmp3lame", "-b:a", "128k",
        str(out_master)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    print("[3/3] Вычисление SHA-256 и регистрация карточки...")
    with open(out_master, "rb") as f:
        h = hashlib.sha256(f.read()).hexdigest()

    res_dur = subprocess.run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(out_master)
    ], capture_output=True, text=True)
    duration = round(float(res_dur.stdout.strip() or 0.0), 1)

    if "audio" not in card or not isinstance(card["audio"], dict):
        card["audio"] = {}
    card["audio"]["master_sha256"] = h
    card["audio"]["duration_sec"] = duration
    card["audio"]["file_path"] = str(out_master)
    card["status"] = "ready_for_broadcast"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(card, f, ensure_ascii=False, indent=2)

    print(f"[OK] Готово! Хронометраж: {duration}с | SHA-256: {h}")

if __name__ == "__main__":
    asyncio.run(main())
