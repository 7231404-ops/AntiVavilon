#!/usr/bin/env python3
import os
import sys
import asyncio
import subprocess
import edge_tts
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE_DIR = os.path.expanduser("~/AntiVavilon/media_pipeline")
OUT_DIR = os.path.join(BASE_DIR, "output")
TEMP_DIR = os.path.join(BASE_DIR, "temp")
FONT_FILE = os.path.join(BASE_DIR, "fonts/Roboto-Bold.ttf")
BEAT_FILE = os.path.join(BASE_DIR, "commercial_assets/promo_beat.aac")

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

def load_font(size):
    if os.path.exists(FONT_FILE):
        try:
            return ImageFont.truetype(FONT_FILE, size)
        except Exception:
            pass
    return ImageFont.load_default()

def generate_promo_card(title, price, subtitle, contact, photo_path, out_card_path):
    width, height = 1080, 1920
    img = Image.new("RGB", (width, height), (16, 20, 28))
    draw = ImageDraw.Draw(img)

    f_badge = load_font(42)
    f_title = load_font(68)
    f_sub = load_font(44)
    f_price = load_font(84)
    f_contact = load_font(46)

    # Внешняя рамка
    draw.rectangle([35, 50, width - 35, height - 50], outline=(45, 55, 75), width=4)

    # Верхний бейдж
    draw.rectangle([70, 90, 580, 180], fill=(225, 29, 72))
    draw.text((100, 110), "В НАЛИЧИИ // ТОП", font=f_badge, fill=(255, 255, 255))

    # Область изображения товара
    box_x1, box_y1, box_x2, box_y2 = 70, 220, width - 70, 1220
    if photo_path and os.path.exists(photo_path):
        try:
            user_photo = Image.open(photo_path).convert("RGB")
            fitted = ImageOps.fit(user_photo, (box_x2 - box_x1, box_y2 - box_y1), method=Image.Resampling.LANCZOS)
            img.paste(fitted, (box_x1, box_y1))
        except Exception:
            draw.rectangle([box_x1, box_y1, box_x2, box_y2], fill=(25, 30, 42))
    else:
        draw.rectangle([box_x1, box_y1, box_x2, box_y2], fill=(25, 30, 42))

    draw.rectangle([box_x1, box_y1, box_x2, box_y2], outline=(55, 68, 92), width=4)

    # Текстовые блоки
    draw.text((70, 1260), title[:30], font=f_title, fill=(255, 255, 255))
    draw.text((70, 1355), subtitle[:42], font=f_sub, fill=(160, 174, 192))

    # Плашка с ценой
    draw.rectangle([70, 1440, 780, 1580], fill=(16, 185, 129))
    draw.text((105, 1465), price, font=f_price, fill=(255, 255, 255))

    # Контактные данные
    draw.line([(70, 1680), (width - 70, 1680)], fill=(45, 55, 75), width=3)
    draw.text((70, 1715), "• Костанай // Доставка и самовывоз", font=f_contact, fill=(200, 210, 225))
    draw.text((70, 1785), f"• Заказ: {contact}", font=f_contact, fill=(255, 255, 255))

    img.save(out_card_path)

async def synth_voice(text, out_path):
    communicate = edge_tts.Communicate(text, voice="ru-RU-DmitryNeural", rate="+15%")
    await communicate.save(out_path)

def main():
    title = sys.argv[1] if len(sys.argv) > 1 else "Автосканер Launch X431"
    price = sys.argv[2] if len(sys.argv) > 2 else "65 000 ₸"
    subtitle = sys.argv[3] if len(sys.argv) > 3 else "Доставка по Костанаю"
    contact = sys.argv[4] if len(sys.argv) > 4 else "+77051112233"
    photo = sys.argv[5] if len(sys.argv) > 5 else os.path.join(TEMP_DIR, "last_user_photo.jpg")

    card_png = os.path.join(TEMP_DIR, "edge_card.png")
    generate_promo_card(title, price, subtitle, contact, photo, card_png)
    print("[+] Карточка сгенерирована.")

    # Формируем продающий текст с акцентом на Костанай
    speech_text = (
        "Автосканер Лаунч Икс четыреста тридцать один. "
        "Оригинал в наличии в Костанае, есть доставка и самовывоз. "
        "Цена шестьдесят пять тысяч тенге. Заказывайте прямо сейчас!"
    )
    voice_mp3 = os.path.join(TEMP_DIR, "edge_voice.mp3")
    asyncio.run(synth_voice(speech_text, voice_mp3))
    print("[+] Нейроозвучка DmitryNeural успешно сохранена.")

    # Сведение аудио: голос поверх фоновой гитары
    mixed_aac = os.path.join(TEMP_DIR, "edge_mixed.aac")
    cmd_audio = [
        "ffmpeg", "-y",
        "-i", voice_mp3,
        "-stream_loop", "-1", "-i", BEAT_FILE,
        "-filter_complex", "[0:a]volume=1.8[v];[1:a]volume=0.22[m];[v][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "[a]", "-c:a", "aac", "-b:a", "192k",
        mixed_aac
    ]
    subprocess.run(cmd_audio, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # Определение длительности и сборка видео
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mixed_aac],
        stdout=subprocess.PIPE, text=True
    )
    dur = float(res.stdout.strip())
    frames = int(dur * 25)

    out_mp4 = os.path.join(OUT_DIR, "promo_kostanay.mp4")
    cmd_video = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", str(dur), "-i", card_png,
        "-i", mixed_aac,
        "-vf", f"scale=1080:1920,zoompan=z=\x27min(zoom+0.0006,1.04)\x27:x=\x27iw/2-(iw/zoom/2)\x27:y=\x27ih/2-(ih/zoom/2)\x27:d={frames}:s=1080x1920:fps=25,format=yuv420p",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26",
        "-c:a", "copy", "-shortest",
        out_mp4
    ]
    subprocess.run(cmd_video, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"[+] Промо-ролик собран: {out_mp4}")

if __name__ == "__main__":
    main()
