#!/usr/bin/env python3
import os, datetime, urllib.request, json, subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
VOICE_MP3 = BASE / "content" / "audio" / "voice_tmp.mp3"
OUTPUT_MP3 = BASE / "content" / "audio" / "03_radio_client_ru.mp3"
RADIO_MP3 = BASE / "content" / "radio" / "03_radio_client_ru.mp3"
BED_MP3 = BASE / "content" / "music" / "bed.mp3"

OUTPUT_MP3.parent.mkdir(parents=True, exist_ok=True)
RADIO_MP3.parent.mkdir(parents=True, exist_ok=True)

temp_c = "+6"
try:
    req = urllib.request.Request("https://wttr.in/Kostanay?format=j1", headers={"User-Agent": "curl/7.68.0"})
    with urllib.request.urlopen(req, timeout=5) as resp:
        temp_c = json.loads(resp.read().decode())["current_condition"][0]["temp_C"]
except Exception:
    pass

now = datetime.datetime.now()
hour = int(os.getenv("FORCE_HOUR", str(now.hour)))
privet = "Доброе утро, Костанай!" if 5 <= hour < 12 else "Добрый день, друзья!" if 12 <= hour < 18 else "Добрый вечер, Костанай!"

text_client = (
    f"{privet} На часах {now.strftime('%H:%M')}. За бортом {temp_c} градусов. "
    f"Одевайтесь по погоде. Вы на волне Радио-102, город Костанай. "
    f"Берегите себя и близких. Поехали — с музыкой!"
)
print(f"[*] Текст: {text_client}")

# 1. Синтез голоса через gTTS
from gtts import gTTS
lively = text_client.replace("! ", "!... ").replace(". ", ".... ")
tts = gTTS(text=lively, lang='ru', slow=False)
tts.save(str(VOICE_MP3))
print("[+] Голос синтезирован (gTTS)")

# 2. Определение точной длины голоса
duration_cmd = f"ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 {VOICE_MP3}"
v_dur = float(subprocess.check_output(duration_cmd, shell=True).decode().strip())
total_dur = round(v_dur + 1.5, 2)
fade_start = round(v_dur - 0.5, 2)
print(f"[*] Длительность голоса: {v_dur}с, длина трека: {total_dur}с")

# 3. Компактный микс: музыка играет тихо и плавно затухает в конце
if BED_MP3.exists():
    cmd_mix = (
        f'ffmpeg -y -i {VOICE_MP3} -i {BED_MP3} -filter_complex '
        f'"[1:a]volume=0.15,atrim=0:{total_dur},afade=t=out:st={fade_start}:d=2.0[bg];'
        f'[0:a]volume=1.0[fg];[fg][bg]amix=inputs=2:dropout_transition=2" '
        f'-t {total_dur} -b:a 128k {OUTPUT_MP3} -loglevel quiet'
    )
    subprocess.run(cmd_mix, shell=True, check=True)
    print("[+] Микс готов")
else:
    VOICE_MP3.rename(OUTPUT_MP3)

if OUTPUT_MP3.exists():
    RADIO_MP3.unlink(missing_ok=True)
    RADIO_MP3.symlink_to(OUTPUT_MP3)
    kb = OUTPUT_MP3.stat().st_size // 1024
    print(f"[✓] ЭФИРНЫЙ ТРЕК ГОТОВ: {kb} КБ -> {RADIO_MP3}")
