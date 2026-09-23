import os
import asyncio
import subprocess
import tempfile
import requests
import edge_tts
from PIL import Image, ImageDraw, ImageFont
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "modules/radio102/videos_real")
TMP_DIR = os.path.join(BASE_DIR, "media/temp_frames")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TMP_DIR, exist_ok=True)

W, H = 1080, 1920

# 1. Генерация 4 динамических кадров
def create_frames():
    # Кадр 1: Боль (Красный акцент)
    f1 = Image.new("RGB", (W, H), color=(25, 10, 15))
    d1 = ImageDraw.Draw(f1)
    d1.rectangle([60, 500, W-60, 1100], fill=(45, 15, 25), outline=(255, 60, 60), width=4)
    f1.save(os.path.join(TMP_DIR, "frame_01.png"))

    # Кадр 2: Процесс в Telegram (Интерфейс мессенджера)
    f2 = Image.new("RGB", (W, H), color=(14, 22, 33))
    d2 = ImageDraw.Draw(f2)
    # Имитация сообщений
    d2.rectangle([80, 400, W-200, 600], fill=(24, 37, 51), outline=(0, 150, 255), width=2)
    d2.rectangle([200, 650, W-80, 1150], fill=(43, 82, 120), outline=(0, 255, 180), width=2)
    f2.save(os.path.join(TMP_DIR, "frame_02.png"))

    # Кадр 3: Результат Kaspi (Зеленый статус + чек)
    f3 = Image.new("RGB", (W, H), color=(10, 25, 20))
    d3 = ImageDraw.Draw(f3)
    d3.rectangle([80, 450, W-80, 1050], fill=(18, 48, 38), outline=(0, 255, 120), width=4)
    f3.save(os.path.join(TMP_DIR, "frame_03.png"))

    # Кадр 4: Финальный оффер (Контраст)
    f4 = Image.new("RGB", (W, H), color=(15, 15, 20))
    d4 = ImageDraw.Draw(f4)
    d4.rectangle([80, 500, W-80, 1100], fill=(240, 180, 0), outline=(255, 255, 255), width=4)
    f4.save(os.path.join(TMP_DIR, "frame_04.png"))

create_frames()

# 2. Озвучка с хуком
voice_text = "Хватит выставлять счета вручную. Смотри: пишешь команду — бот за три секунды формирует счет, ловит оплату Kaspi и выдает клиенту готовый акт. Внедрение под ключ всего пятнадцать тысяч тенге. Ссылка в профиле."
voice_path = os.path.join(TMP_DIR, "action_voice.mp3")

async def gen_voice():
    comm = edge_tts.Communicate(voice_text, "ru-RU-DmitryNeural", rate="+15%")
    await comm.save(voice_path)

print("🎙 Синтез динамичной озвучки...")
asyncio.run(gen_voice())

# 3. Сборка видео через FFmpeg с динамической сменой экранов и титрами
out_video = os.path.join(OUT_DIR, "action_kaspi_demo.mp4")

# Формируем тексты титров
def write_txt(fname, text):
    p = os.path.join(TMP_DIR, fname)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p

t1 = write_txt("t1.txt", "ВЫ ВСЕ ЕЩЕ ВЫСТАВЛЯЕТЕ\nСЧЕТА ВРУЧНУЮ?")
t2 = write_txt("t2.txt", "КОМАНДА /invoice\n→ СЧЕТ ГОТОВ ЗА 3 СЕК")
t3 = write_txt("t3.txt", "✅ ОПЛАТА ПОСТУПИЛА\nАКТ ОТПРАВЛЕН КЛИЕНТУ")
t4 = write_txt("t4.txt", "АВТОМАТИЗАЦИЯ KASPI\n15 000 ₸ РАЗОВО\n\nССЫЛКА В ШАПКЕ ПРОФИЛЯ")

print("🎬 Рендер динамичного демо-ролика...")

filter_complex = (
    f"[0:v]drawtext=textfile='{t1}':fontcolor=0xffffff:fontsize=52:x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=0xcc0000@0.9:boxborderw=20,trim=duration=3.5[v1];"
    f"[1:v]drawtext=textfile='{t2}':fontcolor=0x00ffff:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=0x001122@0.9:boxborderw=20,trim=duration=4.5[v2];"
    f"[2:v]drawtext=textfile='{t3}':fontcolor=0x00ff66:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=0x002211@0.9:boxborderw=20,trim=duration=4.0[v3];"
    f"[3:v]drawtext=textfile='{t4}':fontcolor=0x000000:fontsize=50:x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=0xffffff@0.9:boxborderw=20,trim=duration=3.5[v4];"
    f"[v1][v2][v3][v4]concat=n=4:v=1:a=0[outv]"
)

cmd = [
    "ffmpeg", "-y",
    "-loop", "1", "-i", os.path.join(TMP_DIR, "frame_01.png"),
    "-loop", "1", "-i", os.path.join(TMP_DIR, "frame_02.png"),
    "-loop", "1", "-i", os.path.join(TMP_DIR, "frame_03.png"),
    "-loop", "1", "-i", os.path.join(TMP_DIR, "frame_04.png"),
    "-i", voice_path,
    "-filter_complex", filter_complex,
    "-map", "[outv]",
    "-map", "4:a",
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    out_video
]

subprocess.run(cmd, check=True)
print(f"✅ Боевой ролик готов: {out_video}")

# 4. Отправка в Telegram
if BOT_TOKEN and ADMIN_ID:
    print("📤 Отправка в Telegram...")
    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
    caption = (
        "🔥 **БОЕВОЙ ДЕМО-СКРИНКАСТ ДЛЯ REELS / TIKTOK**\n\n"
        "⚡️ **Хронометраж:** 15 сек (динамика каждые 3-4 сек)\n"
        "🎯 **Боль:** ручное выставление счетов\n"
        "💰 **Оффер:** 15 000 ₸ разово\n\n"
        "🔗 Ссылка для био: `https://t.me/A18_SYSTEMS_bot?start=demo_reels`"
    )
    with open(out_video, "rb") as vf:
        requests.post(url, files={"video": vf}, data={
            "chat_id": str(ADMIN_ID).strip(),
            "caption": caption,
            "parse_mode": "Markdown",
            "supports_streaming": True
        }, timeout=180)
    print("✅ Ролик доставлен в Telegram!")

