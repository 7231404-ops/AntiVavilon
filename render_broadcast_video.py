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
MEDIA_DIR = os.path.join(BASE_DIR, "media/footages")
OUT_DIR = os.path.join(BASE_DIR, "modules/radio102/videos_real")

os.makedirs(MEDIA_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

# Прямая загрузка ультра-четкого футуристичного кадра (Supercomputer / AI Server Room / Wikimedia)
img_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0c/Summit_supercomputer.jpg/1920px-Summit_supercomputer.jpg"
img_path = os.path.join(MEDIA_DIR, "ai_supercomputer.jpg")

if not os.path.exists(img_path) or os.path.getsize(img_path) < 50000:
    print("📥 Скачивание студийного визуального ряда высокого разрешения...")
    headers = {"User-Agent": "AntiVavilonBot/1.0 (https://t.me/A18_SYSTEMS_bot; contact@a18.local)"}
    r = requests.get(img_url, headers=headers, timeout=30)
    with open(img_path, "wb") as f:
        f.write(r.content)
    print(f"✅ Изображение загружено ({len(r.content) // 1024} КБ)")

out_video = os.path.join(OUT_DIR, "04_deepmind_broadcast.mp4")
print("🎬 Рендер кинематографичного ролика A18 (Ken Burns Zoom 9:16)...")

with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf:
    tf.write("ИСТОРИЯ DEEPMIND: ПУТЬ К СИЛЬНОМУ ИИ")
    title_txt = tf.name

with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf2:
    tf2.write("ПОДКЛЮЧЕНИЕ К ЯДРУ — ССЫЛКА В ШАПКЕ")
    cta_txt = tf2.name

# FFmpeg: 
# 1. zoompan: плавный динамический зум камеры (наплыв) со скоростью 30 fps
# 2. Масштабирование и кроп в 1080x1920
# 3. Виньетка и цветокоррекция
# 4. Профессиональные плашки новостного ТВ
cmd = [
    "ffmpeg", "-y",
    "-loop", "1", "-i", img_path,
    "-i", AUDIO_FILE,
    "-filter_complex",
    "[0:v]zoompan=z='min(zoom+0.0015,1.3)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1500:s=1080x1920:fps=30,"
    "eq=contrast=1.2:saturation=1.25:brightness=-0.06,"
    "vignette=PI/4[bg];"
    f"[bg]drawtext=text='A18 CORE // СПЕЦВЫПУСК':fontcolor=0x00ffff:fontsize=44:x=(w-text_w)/2:y=240:box=1:boxcolor=0x000000@0.85:boxborderw=16,"
    f"drawtext=textfile='{title_txt}':fontcolor=0xffffff:fontsize=38:x=(w-text_w)/2:y=340:box=1:boxcolor=0x0a001a@0.9:boxborderw=14,"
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
    print(f"✅ Видео готово: {out_video}")
finally:
    if os.path.exists(title_txt):
        os.remove(title_txt)
    if os.path.exists(cta_txt):
        os.remove(cta_txt)

# Отправка в Telegram
if BOT_TOKEN and ADMIN_ID:
    print("📤 Отправка в Telegram...")
    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
    caption = (
        "🎬 **A18 BROADCAST EDITION (Кинематографичный наплыв 9:16)**\n"
        "Живой визуальный ряд (Суперкомпьютер Summit / AI-инфраструктура) + динамическая камера Ken Burns + студийный диктор.\n\n"
        "🔗 Ссылка: `https://t.me/A18_SYSTEMS_bot?start=tiktok_deepmind`"
    )
    with open(out_video, "rb") as vf:
        requests.post(url, files={"video": vf}, data={
            "chat_id": str(ADMIN_ID).strip(),
            "caption": caption,
            "parse_mode": "Markdown",
            "supports_streaming": True
        }, timeout=180)
    print("✅ Ролик успешно доставлен в чат!")
