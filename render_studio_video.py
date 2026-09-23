import os
import subprocess
import tempfile
import requests
from dotenv import load_dotenv
from PIL import Image, ImageDraw, ImageFont

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

BASE_DIR = os.path.expanduser("~/AntiVavilon")
AUDIO_FILE = os.path.join(BASE_DIR, "modules/radio102/media/04_deepmind_story_ru.mp3")
MEDIA_DIR = os.path.join(BASE_DIR, "media/studio")
OUT_DIR = os.path.join(BASE_DIR, "modules/radio102/videos_real")

os.makedirs(MEDIA_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

studio_img_path = os.path.join(MEDIA_DIR, "studio_anchor.jpg")

# 1. Локальная генерация студийного кадра 1080x1920
img = Image.new("RGB", (1080, 1920), color=(10, 12, 24))
draw = ImageDraw.Draw(img)

# Футуристичный градиентный фон студии
for y in range(1920):
    r = int(12 + (y / 1920) * 18)
    g = int(15 + (y / 1920) * 22)
    b = int(35 + (y / 1920) * 45)
    draw.line([(0, y), (1080, y)], fill=(r, g, b))

# Студийные неоновые световые колонны на фоне
draw.rectangle([120, 0, 140, 1920], fill=(0, 220, 255))
draw.rectangle([940, 0, 960, 1920], fill=(255, 0, 128))

# Контур студийного диктора / кибер-аватара
# Голова и плечи
draw.ellipse([440, 680, 640, 880], fill=(210, 180, 150), outline=(0, 255, 255), width=3)
draw.polygon([(260, 1450), (820, 1450), (700, 920), (380, 920)], fill=(20, 25, 45), outline=(255, 0, 128), width=3)
# Голографические очки/визор
draw.rectangle([470, 750, 610, 785], fill=(0, 255, 255))

# Студийный микрофон
draw.ellipse([510, 1020, 570, 1140], fill=(80, 80, 90), outline=(255, 255, 255), width=2)
draw.rectangle([535, 1140, 545, 1380], fill=(120, 120, 130))

img.save(studio_img_path, quality=95)
print(f"✅ Локальный студийный кадр создан: {studio_img_path}")

out_video = os.path.join(OUT_DIR, "04_deepmind_studio_pro.mp4")
print("🎬 Рендер кинематографичного ТВ-выпуска A18 (9:16)...")

with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf:
    tf.write("ИСТОРИЯ DEEPMIND: ПУТЬ К AGI")
    title_txt = tf.name

with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf2:
    tf2.write("ССЫЛКА В ОПИСАНИИ ПРОФИЛЯ")
    cta_txt = tf2.name

# FFmpeg: наплыв камеры Ken Burns (зуммирование кадра диктора) + эфирные титры
cmd = [
    "ffmpeg", "-y",
    "-loop", "1", "-i", studio_img_path,
    "-i", AUDIO_FILE,
    "-filter_complex",
    "[0:v]zoompan=z='min(zoom+0.0008,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1500:s=1080x1920:fps=30,"
    "vignette=PI/4[bg];"
    f"[bg]drawtext=text='A18 NEWS // СПЕЦИАЛЬНЫЙ ВЫПУСК':fontcolor=0x00ffff:fontsize=42:x=(w-text_w)/2:y=240:box=1:boxcolor=0x000000@0.85:boxborderw=16,"
    f"drawtext=textfile='{title_txt}':fontcolor=0xffffff:fontsize=38:x=(w-text_w)/2:y=340:box=1:boxcolor=0x0b001a@0.9:boxborderw=14,"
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
    print("📤 Отправка в Telegram...")
    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
    caption = (
        "🎬 **A18 STUDIO PRO (Эфирный ТВ-выпуск 9:16)**\n"
        "Студийный кадр + плавный наплыв камеры на диктора + голос без осциллографа.\n\n"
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
