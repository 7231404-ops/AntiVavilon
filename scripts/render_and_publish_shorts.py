#!/usr/bin/env python3
import os
import subprocess
import tempfile
import urllib.request
import urllib.parse
from pathlib import Path

MEDIA_DIR = Path.home() / "AntiVavilon" / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4 = MEDIA_DIR / "math_oscillator_432hz.mp4"

print("🎬 1. Генерация вирального математического Shorts (9:16, 432 Гц)...")

ass_content = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Formula,Sans,88,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,0,2,40,40,1500,1
Style: SubTitle,Sans,40,&H0058A6FF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,1,0,2,40,40,1380,1
Style: Frequency,Sans,46,&H0050B93F,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,1,0,2,40,40,650,1
Style: Status,Sans,34,&H00D9D1C9,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,2,40,40,480,1
Style: Tag,Sans,38,&H002299D2,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,1,0,2,40,40,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:15.00,Formula,,0,0,0,,0 + 0 = 1
Dialogue: 0,0:00:00.00,0:00:15.00,SubTitle,,0,0,0,,СИНТЕЗ ИЗ ПУСТОТЫ // АЛГОРИТМ A18
Dialogue: 0,0:00:00.00,0:00:15.00,Frequency,,0,0,0,,● ЧАСТОТА РЕЗОНАНСА: 432 Hz
Dialogue: 0,0:00:00.00,0:00:15.00,Status,,0,0,0,,УЗЕЛ: ТЧ-20 КОСТАНАЙ\\nРЕЖИМ: AIR-GAP АВТОНОМИЯ\\nБАЗА ЗНАНИЙ: 10,796 ДОКУМЕНТОВ
Dialogue: 0,0:00:00.00,0:00:15.00,Tag,,0,0,0,,A18 SYSTEMS // КАЗАХСТАН
"""

with tempfile.NamedTemporaryFile("w", suffix=".ass", delete=False) as f:
    f.write(ass_content)
    ass_path = f.name

# Сборка через FFmpeg с визуализацией частоты
cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "color=c=0x080c10:s=1080x1920:d=15:r=30",
    "-f", "lavfi", "-i", "sine=frequency=432:sample_rate=44100:duration=15",
    "-filter_complex",
    f"[1:a]asplit=2[a_out][a_wave];[a_wave]showwaves=s=1080x360:mode=line:colors=0x00ffcc[wave];[0:v][wave]overlay=0:850[bg_wave];[bg_wave]subtitles={ass_path}[v_out]",
    "-map", "[v_out]",
    "-map", "[a_out]",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "128k",
    str(OUT_MP4)
]

res = subprocess.run(cmd, capture_output=True, text=True)
if os.path.exists(ass_path):
    os.remove(ass_path)

if res.returncode != 0 or not OUT_MP4.exists():
    print("❌ Ошибка при генерации:", res.stderr[-400:])
    exit(1)

size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
print(f"✅ Видео успешно сформировано: {OUT_MP4} ({size_mb:.2f} МБ)")

# Копирование в локальную память устройства
os.system(f"cp {OUT_MP4} /sdcard/Download/")
print(f"📁 Видео продублировано в /sdcard/Download/{OUT_MP4.name}")

# 2. Выгрузка в Telegram через системного бота
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

if not BOT_TOKEN or not CHAT_ID:
    # Поиск токена в .env файлах проекта
    env_file = Path.home() / "AntiVavilon" / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                BOT_TOKEN = line.split("=", 1)[1].strip()
            elif line.startswith("TELEGRAM_CHAT_ID="):
                CHAT_ID = line.split("=", 1)[1].strip()

if BOT_TOKEN and CHAT_ID:
    print(f"🚀 2. Выгрузка в Telegram чат {CHAT_ID}...")
    curl_cmd = [
        "curl", "-s", "-X", "POST",
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo",
        "-F", f"chat_id={CHAT_ID}",
        "-F", f"video=@{OUT_MP4}",
        "-F", "caption=📐 Математический срез A18 SYSTEMS\nФормула перехода: 0 + 0 = 1\nГармоника: 432 Гц | Узел: ТЧ-20 Костанай",
        "-F", "supports_streaming=true"
    ]
    tg_res = subprocess.run(curl_cmd, capture_output=True, text=True)
    if '"ok":true' in tg_res.stdout:
        print("✅ Видео успешно доставлено в Telegram!")
    else:
        print("⚠ Ответ Telegram:", tg_res.stdout)
else:
    print("ℹ Токены бота не заданы в окружении. Файл сохранен локально и готов к ручной отправке из /sdcard/Download/")
