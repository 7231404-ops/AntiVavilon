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
MEDIA_DIR = os.path.join(BASE_DIR, "media/footages")
OUT_DIR = os.path.join(BASE_DIR, "modules/radio102/videos_real")

os.makedirs(MEDIA_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

tracks = [
    {
        "audio": "modules/radio102/media/05_agi_concept_ru.mp3",
        "out": "05_agi_concept_broadcast.mp4",
        "tag": "A18 CORE // CONCEPT",
        "title": "ЧТО ТАКОЕ НАСТОЯЩИЙ AGI",
        "cta": "ПОДКЛЮЧЕНИЕ: ССЫЛКА В ПРОФИЛЕ",
        "utm": "tiktok_agi_concept"
    },
    {
        "audio": "modules/radio102/media/06_agi_impact_ru.mp3",
        "out": "06_agi_impact_broadcast.mp4",
        "tag": "A18 CORE // ECONOMICS",
        "title": "ВЛИЯНИЕ ИИ НА ЭКОНОМИКУ",
        "cta": "ГОТОВНОСТЬ К ЭРЕ AGI: ССЫЛКА В ШАПКЕ",
        "utm": "tiktok_agi_impact"
    },
    {
        "audio": "modules/radio102/media/07_agi_preparation_ru.mp3",
        "out": "07_agi_preparation_broadcast.mp4",
        "tag": "A18 CORE // SURVIVAL",
        "title": "КАК ПОДГОТОВИТЬСЯ К ЭРЕ AGI",
        "cta": "АКТИВАЦИЯ BOT-ЯДРА В ШАПКЕ",
        "utm": "tiktok_agi_prep"
    }
]

bg_img_path = os.path.join(MEDIA_DIR, "studio_background.png")
if not os.path.exists(bg_img_path):
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h), color=(10, 8, 20))
    draw = ImageDraw.Draw(img)
    for y in range(0, h, 40):
        alpha = int(25 + (y / h) * 45)
        draw.line([(0, y), (w, y)], fill=(20, 40, alpha), width=1)
    for x in range(0, w, 40):
        draw.line([(x, 0), (x, h)], fill=(15, 25, 50), width=1)
    draw.ellipse([w//2 - 260, h//2 - 360, w//2 + 260, h//2 + 160], outline=(0, 255, 200), width=3)
    draw.ellipse([w//2 - 200, h//2 - 300, w//2 + 200, h//2 + 100], outline=(0, 150, 255), width=2)
    draw.ellipse([w//2 - 120, h//2 - 220, w//2 + 120, h//2 + 20], fill=(0, 80, 160))
    img.save(bg_img_path, "PNG")

for item in tracks:
    audio_path = os.path.join(BASE_DIR, item["audio"])
    out_video = os.path.join(OUT_DIR, item["out"])
    
    if not os.path.exists(audio_path):
        print(f"⚠️ Аудиофайл не найден: {audio_path}, пропускаем...")
        continue

    print(f"🎬 Монтаж ролика: {item['title']}...")
    
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf:
        tf.write(item["title"])
        title_txt = tf.name

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf2:
        tf2.write(item["cta"])
        cta_txt = tf2.name

    tag_escaped = item["tag"]
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", bg_img_path,
        "-i", audio_path,
        "-filter_complex",
        f"[0:v]drawtext=text='{tag_escaped}':fontcolor=0x00ffff:fontsize=46:x=(w-text_w)/2:y=240:box=1:boxcolor=0x000000@0.85:boxborderw=16,"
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

    if BOT_TOKEN and ADMIN_ID:
        print(f"📤 Отправка {item['out']} в Telegram...")
        url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
        caption = (
            f"🎬 **{item['tag']} (9:16 HD)**\n"
            f"📌 **{item['title']}**\n\n"
            f"🔗 Ссылка: `https://t.me/A18_SYSTEMS_bot?start={item['utm']}`"
        )
        with open(out_video, "rb") as vf:
            requests.post(url, files={"video": vf}, data={
                "chat_id": str(ADMIN_ID).strip(),
                "caption": caption,
                "parse_mode": "Markdown",
                "supports_streaming": True
            }, timeout=180)
        print("✅ Успешно доставлено!")

print("\n🚀 Пакетная генерация студийных выпусков завершена!")
