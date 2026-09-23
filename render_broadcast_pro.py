import os
import subprocess
import tempfile
import requests
from PIL import Image, ImageDraw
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

# 1. Программная генерация студийного кибер-фона высокой четкости (1080x1920)
bg_img_path = os.path.join(MEDIA_DIR, "studio_background.png")
print("🎨 Генерация студийного постера A18...")

w, h = 1080, 1920
img = Image.new("RGB", (w, h), color=(10, 8, 20))
draw = ImageDraw.Draw(img)

# Студийный градиент и сетка
for y in range(0, h, 40):
    alpha = int(25 + (y / h) * 45)
    draw.line([(0, y), (w, y)], fill=(20, 40, alpha), width=1)
for x in range(0, w, 40):
    draw.line([(x, 0), (x, h)], fill=(15, 25, 50), width=1)

# Центральная светящаяся матрица AGI
draw.ellipse([w//2 - 260, h//2 - 360, w//2 + 260, h//2 + 160], outline=(0, 255, 200), width=3)
draw.ellipse([w//2 - 200, h//2 - 300, w//2 + 200, h//2 + 100], outline=(0, 150, 255), width=2)
draw.ellipse([w//2 - 120, h//2 - 220, w//2 + 120, h//2 + 20], fill=(0, 80, 160))

img.save(bg_img_path, "PNG")
print("✅ Студийный визуал создан.")

# 2. Подготовка титров
with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf:
    tf.write("ИСТОРИЯ DEEPMIND: ПУТЬ К СИЛЬНОМУ ИИ")
    title_txt = tf.name

with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf2:
    tf2.write("ДОСТУП В ЯДРО: ССЫЛКА В ПРОФИЛЕ")
    cta_txt = tf2.name

out_video = os.path.join(OUT_DIR, "04_deepmind_broadcast.mp4")
print("🎬 Сборка студийного выпуска Full HD (9:16)...")

# 3. Легкий и стабильный рендер без утечек памяти
cmd = [
    "ffmpeg", "-y",
    "-loop", "1", "-i", bg_img_path,
    "-i", AUDIO_FILE,
    "-filter_complex",
    f"[0:v]drawtext=text='A18 CORE // СПЕЦВЫПУСК':fontcolor=0x00ffff:fontsize=46:x=(w-text_w)/2:y=240:box=1:boxcolor=0x000000@0.85:boxborderw=16,"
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
    print(f"✅ Рендер завершен: {out_video}")
finally:
    if os.path.exists(title_txt):
        os.remove(title_txt)
    if os.path.exists(cta_txt):
        os.remove(cta_txt)

# 4. Отправка в Telegram
if BOT_TOKEN and ADMIN_ID:
    print("📤 Отправка ролика в Telegram...")
    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
    caption = (
        "🎬 **A18 CORE // СТУДИЙНЫЙ ВЫПУСК (9:16 HD)**\n"
        "Качественный студийный дизайн + дикторский голос.\n\n"
        "🔗 Ссылка: `https://t.me/A18_SYSTEMS_bot?start=tiktok_deepmind`"
    )
    with open(out_video, "rb") as vf:
        requests.post(url, files={"video": vf}, data={
            "chat_id": str(ADMIN_ID).strip(),
            "caption": caption,
            "parse_mode": "Markdown",
            "supports_streaming": True
        }, timeout=180)
    print("✅ Доставлено в Telegram!")
