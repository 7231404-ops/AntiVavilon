import os
import subprocess
import tempfile
import requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

BASE_DIR = os.path.expanduser("~/AntiVavilon")
AUDIO_FILE = os.path.join(BASE_DIR, "modules/radio102/media/04_deepmind_story_ru.mp3")
FOOTAGE_DIR = os.path.join(BASE_DIR, "media/footages")
OUT_DIR = os.path.join(BASE_DIR, "modules/radio102/videos_real")

os.makedirs(FOOTAGE_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

footage_path = os.path.join(FOOTAGE_DIR, "cyber_stream.mp4")

# Скачиваем стабильный открытый HD-футаж через curl
if not os.path.exists(footage_path) or os.path.getsize(footage_path) < 500000:
    print("📥 Скачивание HD-видеоряда (CDN)...")
    url = "https://cdn.pixabay.com/video/2019/04/16/22880-330689975_large.mp4"
    subprocess.run(["curl", "-L", "-k", "-s", "-A", "Mozilla/5.0", url, "-o", footage_path], check=True)
    print(f"✅ Загружено ({os.path.getsize(footage_path) // 1024} КБ)")

out_video = os.path.join(OUT_DIR, "04_deepmind_real_footage.mp4")
print("🎬 Монтаж кинематографичного ролика A18 (9:16 1080x1920)...")

with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf:
    tf.write("ИСТОРИЯ DEEPMIND: ПУТЬ К AGI")
    title_txt = tf.name

with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf2:
    tf2.write("ССЫЛКА В ШАПКЕ ПРОФИЛЯ")
    cta_txt = tf2.name

# FFmpeg: вертикальный кроп 9:16 + цветокоррекция + киноплашки + диктор
cmd = [
    "ffmpeg", "-y",
    "-stream_loop", "-1", "-i", footage_path,
    "-i", AUDIO_FILE,
    "-filter_complex",
    "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
    "eq=contrast=1.15:saturation=1.25:brightness=-0.08[bg];"
    f"[bg]drawtext=text='A18 CORE // AI DISPATCH':fontcolor=0x00ffff:fontsize=46:x=(w-text_w)/2:y=240:box=1:boxcolor=0x000000@0.85:boxborderw=16,"
    f"drawtext=textfile='{title_txt}':fontcolor=0xffffff:fontsize=40:x=(w-text_w)/2:y=340:box=1:boxcolor=0x0b001a@0.9:boxborderw=14,"
    f"drawtext=textfile='{cta_txt}':fontcolor=0xffcc00:fontsize=36:x=(w-text_w)/2:y=H-300:box=1:boxcolor=0x000000@0.85:boxborderw=14[outv]",
    "-map", "[outv]",
    "-map", "1:a",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    out_video
]

try:
    subprocess.run(cmd, check=True)
    print(f"✅ Рендер готов: {out_video}")
finally:
    if os.path.exists(title_txt):
        os.remove(title_txt)
    if os.path.exists(cta_txt):
        os.remove(cta_txt)

# Отправка в Telegram
if BOT_TOKEN and ADMIN_ID:
    print("📤 Отправка ролика в Telegram...")
    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
    caption = (
        "🎬 **A18 CINEMATIC B-ROLL (Живой видеоряд 9:16)**\n"
        "Реальный Full HD видеоряд + голос диктора.\n\n"
        "🔗 Ссылка: `https://t.me/A18_SYSTEMS_bot?start=tiktok_deepmind`"
    )
    with open(out_video, "rb") as vf:
        requests.post(url, files={"video": vf}, data={
            "chat_id": str(ADMIN_ID).strip(),
            "caption": caption,
            "parse_mode": "Markdown",
            "supports_streaming": True
        }, timeout=180)
    print("✅ Успешно доставлено в чат!")
