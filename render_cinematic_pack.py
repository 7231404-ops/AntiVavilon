import os
import subprocess
import tempfile
import requests
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

BASE_DIR = os.path.expanduser("~/AntiVavilon")
AUDIO_DIR = os.path.join(BASE_DIR, "modules/radio102/media")
OUT_DIR = os.path.join(BASE_DIR, "modules/radio102/videos_hd")
os.makedirs(OUT_DIR, exist_ok=True)

targets = [
    ("04_deepmind_story_ru.mp3", "ИСТОРИЯ DEEPMIND — ПУТЬ К ИИ", "tiktok_deepmind"),
    ("05_agi_concept_ru.mp3", "ЧТО ТАКОЕ НАСТОЯЩИЙ AGI?", "tiktok_agi_concept"),
    ("06_agi_impact_ru.mp3", "ВЛИЯНИЕ ИИ НА ЭКОНОМИКУ", "tiktok_agi_impact"),
    ("07_agi_preparation_ru.mp3", "КАК ПОДГОТОВИТЬСЯ К ЭРЕ AGI", "tiktok_agi_prep")
]

def render_and_send(mp3_filename, title, utm_tag):
    input_audio = os.path.join(AUDIO_DIR, mp3_filename)
    if not os.path.exists(input_audio):
        print(f"⚠️ Файл не найден: {input_audio}")
        return
        
    out_video = os.path.join(OUT_DIR, f"{os.path.splitext(mp3_filename)[0]}_pro.mp4")
    print(f"\n🎬 [РЕНДЕР HD 1080x1920] Сборка: {title}...")

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf:
        tf.write(title)
        title_txt_path = tf.name

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as tf2:
        tf2.write("ДОСТУП В ЯДРО — ССЫЛКА В ПРОФИЛЕ")
        cta_txt_path = tf2.name

    # Кинематографичный пайплайн:
    # 1. color=c=0x0a051b (глубокий киберпанк-индиго фон 1080x1920)
    # 2. Неоновый анализатор спектра showwaves (бирюзовый + маджента)
    # 3. Радиальное свечение avectorscope
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", "color=c=0x060212:s=1080x1920:r=30",
        "-i", input_audio,
        "-filter_complex",
        "[1:a]showwaves=s=960x420:mode=p2p:colors=0x00ffff|0xff007f:scale=cbrt[wave];"
        "[0:v][wave]overlay=(W-w)/2:(H-h)/2+120[v1];"
        f"[v1]drawtext=text='A18 CORE // ANTI-BABYLON':fontcolor=0x00ffff:fontsize=46:x=(w-text_w)/2:y=240:box=1:boxcolor=0x000000@0.85:boxborderw=16,"
        f"drawtext=textfile='{title_txt_path}':fontcolor=0xffffff:fontsize=38:x=(w-text_w)/2:y=340:box=1:boxcolor=0x15002a@0.9:boxborderw=14,"
        f"drawtext=textfile='{cta_txt_path}':fontcolor=0xffcc00:fontsize=36:x=(w-text_w)/2:y=H-320:box=1:boxcolor=0x000000@0.85:boxborderw=14[outv]",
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
        if os.path.exists(title_txt_path):
            os.remove(title_txt_path)
        if os.path.exists(cta_txt_path):
            os.remove(cta_txt_path)
    
    if BOT_TOKEN and ADMIN_ID:
        print(f"📤 Отправка в Telegram...")
        deep_link = f"https://t.me/A18_SYSTEMS_bot?start={utm_tag}"
        caption = (
            f"🎬 **A18 PRO КРЕАТИВ (9:16 HD)**\n"
            f"📌 **Тема:** {title}\n\n"
            f"🔗 **Ссылка под ролик:**\n`{deep_link}`"
        )
        url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
        with open(out_video, "rb") as vf:
            requests.post(url, files={"video": vf}, data={
                "chat_id": str(ADMIN_ID).strip(),
                "caption": caption,
                "parse_mode": "Markdown",
                "supports_streaming": True
            }, timeout=180)
        print("✅ Успешно доставлено в чат!")

for mp3_f, t, tag in targets:
    render_and_send(mp3_f, t, tag)

print("\n🚀 Вся серия роликов A18 PRO отрендерена и отправлена в Telegram.")
