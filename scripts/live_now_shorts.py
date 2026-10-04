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

OUT_VOICE = os.path.join(TMP_DIR, "live_voice.mp3")
OUT_VIDEO = os.path.join(SHORTS_DIR, "live_now.mp4")
TOKEN_FILE = os.path.join(BASE, "data", "bot_token.txt")

# Безопасное получение CHAT_ID из окружения или файла секретов
CHAT_ID = os.environ.get("A18_CHAT_ID")
if not CHAT_ID:
    vault_file = os.path.expanduser("~/.a18_vault/.env.secrets")
    if os.path.exists(vault_file):
        with open(vault_file) as vf:
            for line in vf:
                if line.startswith("A18_CHAT_ID="):
                    CHAT_ID = line.strip().split("=", 1)[1].strip('"\'')
CHAT_ID = CHAT_ID or "1853566764"

# Фиксация реального времени
now = datetime.now()
time_text = now.strftime("%H часов %M минут")
date_text = now.strftime("%d сентября 2026 года")

live_text = (
    f"Говорит сервер ТЧ-20. Костанай. На часах {time_text}, {date_text}. "
    f"Прямой эфир. Все службы узла в строю, казна зафиксирована, работаем на частоте 432 герца."
)

print(f"[1/4] Генерация начитки через gTTS:\n\"{live_text}\"")
tts = gTTS(text=live_text, lang='ru', slow=False)
tts.save(OUT_VOICE)

# Длительность
cmd_len = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", OUT_VOICE]
duration = float(subprocess.check_output(cmd_len).decode().strip())
print(f"[*] Длительность: {duration:.2f} сек.")

with open(TOKEN_FILE, "r") as f:
    BOT_TOKEN = f.read().strip()

print("[2/4] Рендер видео в ffmpeg...")
cmd_render = [
    "ffmpeg", "-y",
    "-i", OUT_VOICE,
    "-f", "lavfi", "-t", str(duration), "-i", "sine=frequency=432:sample_rate=44100",
    "-filter_complex",
    "[1:a]volume=0.15[bg];"
    "[0:a][bg]amix=inputs=2:duration=first[a_mix];"
    "[a_mix]asplit=2[a_out][a_wave];"
    "[a_wave]showwaves=s=1080x1920:mode=p2p:colors=0x00FFB4:rate=30[v_out]",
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

print("[3/4] Отправка в Telegram...")
caption = f"🔴 <b>ПРЯМОЙ СИНТЕЗ ТЧ-20</b>\n\n{live_text}"
curl_cmd = [
    "curl", "-s", "-X", "POST",
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo",
    "-F", f"chat_id={CHAT_ID}",
    "-F", f"video=@{OUT_VIDEO}",
    "-F", f"caption={caption}",
    "-F", "parse_mode=HTML"
]

res = subprocess.run(curl_cmd, capture_output=True, text=True)
print(f"[TG RESPONSE] {res.stdout[:200]}")
if '"ok":true' not in res.stdout:
    print("[TG ERROR]", res.stdout)
    exit(1)

print("[4/4] [OK] Видео успешно доставлено!")
