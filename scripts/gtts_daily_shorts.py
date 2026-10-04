#!/usr/bin/env python3
import os
import random
import subprocess
from datetime import datetime
from gtts import gTTS

BASE = os.path.expanduser("~/AntiVavilon")
TMP_DIR = os.path.join(BASE, "media", "tmp")
SHORTS_DIR = os.path.join(BASE, "media", "shorts")
os.makedirs(TMP_DIR, exist_ok=True)
os.makedirs(SHORTS_DIR, exist_ok=True)

OUT_VOICE = os.path.join(TMP_DIR, "voice_gen.mp3")
OUT_VIDEO = os.path.join(SHORTS_DIR, "radio102_fresh_gtts.mp4")
TOKEN_FILE = os.path.join(BASE, "data", "bot_token.txt")
CHAT_ID = "1853566764"

TOPICS = [
    (
        "Радио 102. Костанай. Время два ночи. Вавилон спит в кредитах и чужих облаках, "
        "а сервер ТЧ-20 работает на земле. Настоящий хозяин держит данные у себя. Настройся на 432 герца."
    ),
    (
        "Внимание, проверка контура. Если твой бизнес встает без интернета — это не твой бизнес, "
        "это аренда чужой воли. Антивавилон возвращает контроль. Мы на волне 432 герца."
    ),
    (
        "На базаре говорят: нейросеть вырастила мясо. А у нас на узле чистая физика: "
        "волна Верди, локальный сервер и никаких посредников. Радио 102, город Костанай."
    ),
    (
        "Очередной день, очередная сводка. Владелец спит — узел караулит заявки. "
        "Ноль облаков, монолитный контур. Звучит частота природного строя."
    )
]

chosen_text = random.choice(TOPICS)
date_str = datetime.now().strftime("%d.%m.%Y %H:%M")
print(f"[1/4] Генерация свежей начитки через gTTS:\n\"{chosen_text}\"")

# Синтез свежего голоса
tts = gTTS(text=chosen_text, lang='ru', slow=False)
tts.save(OUT_VOICE)

# Узнаем точную длительность начитки
cmd_len = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", OUT_VOICE]
duration = float(subprocess.check_output(cmd_len).decode().strip())
print(f"[*] Длительность начитки: {duration:.2f} сек.")

with open(TOKEN_FILE, "r") as f:
    BOT_TOKEN = f.read().strip()

print("[2/4] Синтез фонового тона 432 Гц и сборка видео...")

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

res = subprocess.run(cmd_render, capture_output=True, text=True)
if res.returncode != 0:
    print(f"[!] Ошибка ffmpeg:\n{res.stderr[-500:]}")
    exit(1)

print("[3/4] Доставка видео в Telegram...")
caption = (
    f"🎙 <b>РАДИО-102 • СВЕЖИЙ ВЫПУСК gTTS</b>\n\n"
    f"• Текст: <i>«{chosen_text}»</i>\n"
    f"• Время: {date_str}\n"
    f"• Фоновый резонанс: 432 Гц\n"
    f"• Длительность: {duration:.1f} сек.\n\n"
    f"<i>#радио102 #gtts #костанай #shorts</i>"
)

curl_cmd = [
    "curl", "-s", "-X", "POST",
    f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo",
    "-F", f"chat_id={CHAT_ID}",
    "-F", f"video=@{OUT_VIDEO}",
    "-F", f"caption={caption}",
    "-F", "parse_mode=HTML"
]
subprocess.run(curl_cmd)
print("\n[4/4] [OK] Свежесгенерированный ролик успешно доставлен в Telegram!")
