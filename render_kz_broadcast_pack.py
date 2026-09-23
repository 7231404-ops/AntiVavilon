import os
import asyncio
import subprocess
import tempfile
import requests
import edge_tts
from PIL import Image, ImageDraw
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

BASE_DIR = os.path.expanduser("~/AntiVavilon")
AUDIO_DIR = os.path.join(BASE_DIR, "modules/radio102/media")
MEDIA_DIR = os.path.join(BASE_DIR, "media/footages")
OUT_DIR = os.path.join(BASE_DIR, "modules/radio102/videos_real")

os.makedirs(AUDIO_DIR, exist_ok=True)
os.makedirs(MEDIA_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

# Сценарии выпусков на казахском языке
kz_episodes = [
    {
        "audio_file": "kz_01_agi_intro.mp3",
        "text": "Жасанды Интеллект дәуірі басталды. A18 жүйесі толық автономды режимде жұмыс істейді. Жаңа мүмкіндіктерді жіберіп алмаңыз.",
        "voice": "kk-KZ-DauletNeural",
        "out": "kz_01_agi_broadcast.mp4",
        "tag": "A18 CORE // QAZAQSHA",
        "title": "ЖАСАНДЫ ИНТЕЛЛЕКТ ДӘУІРІ",
        "cta": "ЖҮЙЕГЕ ҚОСЫЛУ: СІЛТЕМЕ СИПАТТАМАДА",
        "utm": "tiktok_kz_agi"
    },
    {
        "audio_file": "kz_02_concept.mp3",
        "text": "AGI дегеніміз не? Бұл адам деңгейіндегі қуатты жасанды интеллект. Болашаққа бүгіннен бастап дайын болу қажет.",
        "voice": "kk-KZ-DauletNeural",
        "out": "kz_02_concept_broadcast.mp4",
        "tag": "A18 CORE // TECH KZ",
        "title": "AGI ЖӘНЕ БОЛАШАҚ ҚУАТЫ",
        "cta": "ТОЛЫҚ МӘЛІМЕТ БОТТА: СІЛТЕМЕ ПРОФИЛЬДЕ",
        "utm": "tiktok_kz_concept"
    },
    {
        "audio_file": "kz_03_kostanay.mp3",
        "text": "Қостанай және Қазақстан бойынша цифрлық хабар тарату. Радио жүз екі және A18 жүйесі тәулік бойы эфирде.",
        "voice": "kk-KZ-AigulNeural",
        "out": "kz_03_kostanay_broadcast.mp4",
        "tag": "RADIO 102 // KOSTANAY KZ",
        "title": "ҚОСТАНАЙ ЖАҢАЛЫҚТАРЫ ЖӘНЕ ЦИФР",
        "cta": "ТІКЕЛЕЙ ЭФИР: СІЛТЕМЕ ПРОФИЛЬДЕ",
        "utm": "tiktok_kz_news"
    }
]

# Создаем базовый визуальный постер, если его нет
bg_img_path = os.path.join(MEDIA_DIR, "studio_background.png")
if not os.path.exists(bg_img_path):
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h), color=(10, 8, 20))
    draw = ImageDraw.Draw(img)
    for y in range(0, h, 40):
        draw.line([(0, y), (w, y)], fill=(20, 40, 50), width=1)
    for x in range(0, w, 40):
        draw.line([(x, 0), (x, h)], fill=(15, 25, 50), width=1)
    draw.ellipse([w//2 - 260, h//2 - 360, w//2 + 260, h//2 + 160], outline=(0, 255, 200), width=3)
    draw.ellipse([w//2 - 200, h//2 - 300, w//2 + 200, h//2 + 100], outline=(0, 150, 255), width=2)
    img.save(bg_img_path, "PNG")

async def generate_audio(text, voice, out_path):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(out_path)

for item in kz_episodes:
    audio_full_path = os.path.join(AUDIO_DIR, item["audio_file"])
    out_video = os.path.join(OUT_DIR, item["out"])

    print(f"\n🎙 Синтез речи [KZ]: {item['title']}...")
    asyncio.run(generate_audio(item["text"], item["voice"], audio_full_path))

    print(f"🎬 Рендер выпуска Full HD (9:16)...")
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
        "-i", audio_full_path,
        "-filter_complex",
        f"[0:v]drawtext=text='{tag_escaped}':fontcolor=0x00ffff:fontsize=46:x=(w-text_w)/2:y=240:box=1:boxcolor=0x000000@0.85:boxborderw=16,"
        f"drawtext=textfile='{title_txt}':fontcolor=0xffffff:fontsize=38:x=(w-text_w)/2:y=340:box=1:boxcolor=0x0b001a@0.9:boxborderw=14,"
        f"drawtext=textfile='{cta_txt}':fontcolor=0xffcc00:fontsize=34:x=(w-text_w)/2:y=H-300:box=1:boxcolor=0x000000@0.85:boxborderw=14[outv]",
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
        print(f"📤 Отправка в Telegram...")
        url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
        caption = (
            f"🎬 **{item['tag']} (9:16 HD KZ)**\n"
            f"📌 **{item['title']}**\n\n"
            f"🔗 Сілтеме: `https://t.me/A18_SYSTEMS_bot?start={item['utm']}`"
        )
        with open(out_video, "rb") as vf:
            requests.post(url, files={"video": vf}, data={
                "chat_id": str(ADMIN_ID).strip(),
                "caption": caption,
                "parse_mode": "Markdown",
                "supports_streaming": True
            }, timeout=180)
        print("✅ Успешно доставлено!")

print("\n🚀 Казахскоязычная серия выпусков успешно сгенерирована и отправлена!")
