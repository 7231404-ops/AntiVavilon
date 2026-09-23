import os
import asyncio
import subprocess
import requests
import edge_tts
from PIL import Image, ImageDraw, ImageFont
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "modules/radio102/videos_real")
TMP_DIR = os.path.join(BASE_DIR, "media/pro_frames")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TMP_DIR, exist_ok=True)

W, H = 1080, 1920

# Цветовая палитра iOS / Dark Telegram
BG_COLOR = (15, 23, 42)        # Глубокий slate
TG_BG = (24, 34, 45)           # Чат
MSG_OUT = (43, 82, 120)        # Исходящее сообщение
MSG_IN = (33, 47, 61)          # Входящее сообщение
KASPI_RED = (241, 70, 54)      # Фирменный красный Kaspi
ACCENT_GREEN = (34, 197, 94)   # Успех

def draw_header(d, title):
    d.rectangle([0, 0, W, 140], fill=(20, 29, 38))
    # Имитация статус-бара и заголовка
    d.rectangle([W//2 - 100, 20, W//2 + 100, 60], fill=(10, 15, 20)) # Dynamic Island

# Кадр 1: Боль (Рутина / Счета)
def make_frame_1():
    img = Image.new("RGB", (W, H), color=BG_COLOR)
    d = ImageDraw.Draw(img)
    draw_header(d, "Рутина")
    
    # Имитация окна с рутиной
    d.rounded_rectangle([80, 400, W-80, 1200], radius=30, fill=(30, 41, 59), outline=(239, 68, 68), width=4)
    # Иконка ошибки
    d.ellipse([W//2 - 60, 480, W//2 + 60, 600], fill=(239, 68, 68))
    
    img.save(os.path.join(TMP_DIR, "pro_01.png"))

# Кадр 2: Интерфейс Telegram и команда
def make_frame_2():
    img = Image.new("RGB", (W, H), color=TG_BG)
    d = ImageDraw.Draw(img)
    draw_header(d, "A18 Kaspi Bot")
    
    # Исходящее сообщение: /invoice
    d.rounded_rectangle([W - 550, 400, W - 80, 520], radius=24, fill=MSG_OUT)
    
    # Входящее сообщение: Выставленный счет
    d.rounded_rectangle([80, 560, W - 150, 1100], radius=24, fill=MSG_IN, outline=(56, 189, 248), width=3)
    
    # QR-код заглушка
    d.rectangle([140, 750, 360, 970], fill=(255, 255, 255))
    d.rectangle([160, 770, 340, 950], fill=(0, 0, 0))
    d.rectangle([190, 800, 310, 920], fill=(255, 255, 255))

    img.save(os.path.join(TMP_DIR, "pro_02.png"))

# Кадр 3: Пуш от Kaspi Pay + Успех
def make_frame_3():
    img = Image.new("RGB", (W, H), color=TG_BG)
    d = ImageDraw.Draw(img)
    draw_header(d, "A18 Kaspi Bot")

    # Всплывающий нативный PUSH Kaspi
    d.rounded_rectangle([60, 160, W-60, 340], radius=28, fill=(255, 255, 255), outline=KASPI_RED, width=4)
    d.ellipse([90, 200, 170, 280], fill=KASPI_RED) # Логотип Kaspi
    
    # Чат с подтверждением
    d.rounded_rectangle([80, 450, W - 120, 900], radius=24, fill=MSG_IN, outline=ACCENT_GREEN, width=4)
    # Бейдж PAID
    d.rounded_rectangle([120, 490, 350, 560], radius=15, fill=ACCENT_GREEN)

    img.save(os.path.join(TMP_DIR, "pro_03.png"))

# Кадр 4: Финальный оффер
def make_frame_4():
    img = Image.new("RGB", (W, H), color=(10, 15, 26))
    d = ImageDraw.Draw(img)
    
    # Главная карточка
    d.rounded_rectangle([80, 450, W-80, 1250], radius=36, fill=(30, 41, 59), outline=(245, 158, 11), width=5)
    # Кнопка CTA
    d.rounded_rectangle([140, 1050, W-140, 1180], radius=25, fill=(245, 158, 11))

    img.save(os.path.join(TMP_DIR, "pro_04.png"))

make_frame_1()
make_frame_2()
make_frame_3()
make_frame_4()

# Голос с правильными паузами и темпом
voice_text = "Сколько времени ваш бизнес теряет на ручные счета? Смотрите решение. Вводите команду в боте — клиент мгновенно получает счет с Kaspi QR. Оплата падает за секунду, а бот сразу генерирует акт. Настройка под ключ — всего пятнадцать тысяч тенге. Ссылка в профиле."
voice_path = os.path.join(TMP_DIR, "pro_voice.mp3")

async def gen_voice():
    comm = edge_tts.Communicate(voice_text, "ru-RU-DmitryNeural", rate="+10%")
    await comm.save(voice_path)

print("🎙 Синтез дикторской дорожки...")
asyncio.run(gen_voice())

# Текстовые оверлеи с четкой версткой
def write_txt(fname, text):
    p = os.path.join(TMP_DIR, fname)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p

t1 = write_txt("pt1.txt", "ВЫ ВСЕ ЕЩЕ ТРАТИТЕ ЧАСЫ\nНА РУЧНЫЕ СЧЕТА?")
t2 = write_txt("pt2.txt", "КОМАНДА /invoice\n→ СЧЕТ И QR-КОД ЗА 1 СЕК")
t3 = write_txt("pt3.txt", "⚡️ KASPI PAY: +45 000 ₸\nАКТ ОТПРАВЛЕН АВТОМАТИЧЕСКИ")
t4 = write_txt("pt4.txt", "АВТОМАТИЗАЦИЯ KASPI\n15 000 ₸ ПОД КЛЮЧ\n\nССЫЛКА В ШАПКЕ ПРОФИЛЯ")

out_video = os.path.join(OUT_DIR, "pro_kaspi_showcase.mp4")

filter_complex = (
    f"[0:v]drawtext=textfile='{t1}':fontcolor=0xffffff:fontsize=50:x=(w-text_w)/2:y=750:box=1:boxcolor=0x000000@0.8:boxborderw=25,trim=duration=4.0[v1];"
    f"[1:v]drawtext=textfile='{t2}':fontcolor=0x38bdf8:fontsize=46:x=(w-text_w)/2:y=1250:box=1:boxcolor=0x0f172a@0.9:boxborderw=25,trim=duration=4.5[v2];"
    f"[2:v]drawtext=textfile='{t3}':fontcolor=0x22c55e:fontsize=46:x=(w-text_w)/2:y=1050:box=1:boxcolor=0x0f172a@0.9:boxborderw=25,trim=duration=4.0[v3];"
    f"[3:v]drawtext=textfile='{t4}':fontcolor=0xffffff:fontsize=52:x=(w-text_w)/2:y=650:box=1:boxcolor=0x0f172a@0.9:boxborderw=25,trim=duration=4.0[v4];"
    f"[v1][v2][v3][v4]concat=n=4:v=1:a=0[outv]"
)

cmd = [
    "ffmpeg", "-y",
    "-loop", "1", "-i", os.path.join(TMP_DIR, "pro_01.png"),
    "-loop", "1", "-i", os.path.join(TMP_DIR, "pro_02.png"),
    "-loop", "1", "-i", os.path.join(TMP_DIR, "pro_03.png"),
    "-loop", "1", "-i", os.path.join(TMP_DIR, "pro_04.png"),
    "-i", voice_path,
    "-filter_complex", filter_complex,
    "-map", "[outv]",
    "-map", "4:a",
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    out_video
]

print("🎬 Рендер чистого UI-ролика...")
subprocess.run(cmd, check=True)
print(f"✅ Готово: {out_video}")

if BOT_TOKEN and ADMIN_ID:
    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
    caption = (
        "💎 **PRO PRODUCT SHOWCASE (KASPI AUTOMATION)**\n\n"
        "📱 Нативный UI смартфона + Telegram + Kaspi Pay Push\n"
        "⏱ Хронометраж: 16 сек\n"
        "🎯 Фокус: понятная демонстрация продукта для бизнеса"
    )
    with open(out_video, "rb") as vf:
        requests.post(url, files={"video": vf}, data={
            "chat_id": str(ADMIN_ID).strip(),
            "caption": caption,
            "parse_mode": "Markdown",
            "supports_streaming": True
        }, timeout=180)
    print("🚀 Ролик отправлен в Telegram!")
