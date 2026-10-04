#!/usr/bin/env python3
import os
import subprocess
from datetime import datetime
from gtts import gTTS

BASE = os.path.expanduser("~/AntiVavilon")
TMP_DIR = os.path.join(BASE, "media", "tmp")
SHORTS_DIR = os.path.join(BASE, "media", "shorts")
os.makedirs(TMP_DIR, exist_ok=True)
os.makedirs(SHORTS_DIR, exist_ok=True)

OUT_VOICE = os.path.join(TMP_DIR, "lightfield_voice.mp3")
OUT_VIDEO = os.path.join(SHORTS_DIR, "lightfield_432.mp4")
TOKEN_FILE = os.path.join(BASE, "data", "bot_token.txt")

CHAT_ID = os.environ.get("A18_CHAT_ID")
if not CHAT_ID:
    vault_file = os.path.expanduser("~/.a18_vault/.env.secrets")
    if os.path.exists(vault_file):
        with open(vault_file) as vf:
            for line in vf:
                if line.startswith("A18_CHAT_ID="):
                    CHAT_ID = line.strip().split("=", 1)[1].strip('"\'')
CHAT_ID = CHAT_ID or "1853566764"

now = datetime.now()
time_text = now.strftime("%H часов %M минут")
date_text = now.strftime("%d сентября 2026 года")

light_text = (
    f"Радио сто два. Костанай. На часах {time_text}, {date_text}. "
    f"Эпоха плоских экранов подходит к концу. Технология светового поля Солид Лайт "
    f"управляет направлением лучей без очков и шлемов, воссоздавая честный объем. "
    f"Нейросети учатся превращать плоскую картинку в живой волновой фронт. "
    f"Так же и Антивавилон превращает разрозненные биты в монолитную локальную реальность. "
    f"Частота природного строя — четыреста тридцать два герца."
)

print(f"[1/4] Генерация начинки gTTS:\n\"{light_text}\"")
tts = gTTS(text=light_text, lang='ru', slow=False)
tts.save(OUT_VOICE)

cmd_len = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", OUT_VOICE]
duration = float(subprocess.check_output(cmd_len).decode().strip())
print(f"[*] Длительность: {duration:.2f} сек.")

with open(TOKEN_FILE, "r") as f:
    BOT_TOKEN = f.read().strip()

print("[2/4] Рендер объемного вихря светового поля (avectorscope 432/216 Гц)...")
cmd_render = [
    "ffmpeg", "-y",
    "-i", OUT_VOICE,
    "-f", "lavfi", "-t", str(duration), "-i", "sine=frequency=432:sample_rate=44100",
    "-f", "lavfi", "-t", str(duration), "-i", "sine=frequency=216:sample_rate=44100",
    "-filter_complex",
    "[1:a][2:a]amerge=inputs=2,volume=0.20[bg_stereo];"
    "[0:a][bg_stereo]amix=inputs=2:duration=first[a_mix];"
    "[a_mix]asplit=2[a_out][a_scope];"
    "[a_scope]avectorscope=s=1080x1920:m=lissajous:scale=lin:draw=line:rc=0:gc=240:bc=255:rf=0:gf=255:bf=180:zoom=1.45[v_out]",
    "-map", "[v_out]",
    "-map", "[a_out]",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast",
    "-c:a", "aac", "-b:a", "192k",
    "-shortest",
    OUT_VIDEO
]

try:
    subprocess.run(cmd_render, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)
except subprocess.CalledProcessError as e:
    print("[FFMPEG ERROR]", e.stderr.decode()[-500:])
    raise

print("[3/4] Доставка видео в Telegram...")
caption = (
    f"👁 <b>СВЕТОВОЕ ПОЛЕ И РЕЗОНАНС 432 Гц</b>\n\n"
    f"{light_text}\n\n"
    f"• Технология: Solid Light / Light Field Displays\n"
    f"• Визуализация: фазовый векторный тор Лиссажу\n"
    f"• Звуковой базис: 432 Гц + 216 Гц\n\n"
    f"<i>#световоеполе #lightfield #solidlight #432hz #радио102 #shorts</i>"
)

curl_cmd = [
    "curl", "-s", "-X", "POST",
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo",
    "-F", f"chat_id={CHAT_ID}",
    "-F", f"video=@{OUT_VIDEO}",
    "-F", f"caption={caption}",
    "-F", "parse_mode=HTML"
]

res = subprocess.run(curl_cmd, capture_output=True, text=True)
if '"ok":true' not in res.stdout:
    print("[TG ERROR]", res.stdout)
    exit(1)

print("[4/4] [OK] Свежий научно-популярный Shorts доставлен в Telegram!")
