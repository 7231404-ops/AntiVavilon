#!/usr/bin/env python3
import os
import sys
import subprocess
from gtts import gTTS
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

    # Рамка
    draw.rectangle([35, 50, width - 35, height - 50], outline=(45, 55, 75), width=4)

    # Бейдж
    draw.rectangle([70, 90, 580, 180], fill=(225, 29, 72))
    draw.text((100, 110), "В НАЛИЧИИ // ТОП", font=f_badge, fill=(255, 255, 255))

    # Фото товара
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

    # Заголовок и подзаголовок
    draw.text((70, 1260), title[:30], font=f_title, fill=(255, 255, 255))
    draw.text((70, 1355), subtitle[:42], font=f_sub, fill=(160, 174, 192))

    # Цена
    draw.rectangle([70, 1440, 780, 1580], fill=(16, 185, 129))
    draw.text((105, 1465), price, font=f_price, fill=(255, 255, 255))

    # Контакты
    draw.line([(70, 1680), (width - 70, 1680)], fill=(45, 55, 75), width=3)
    draw.text((70, 1715), "• Костанай // Доставка и самовывоз", font=f_contact, fill=(200, 210, 225))
    draw.text((70, 1785), f"• Заказ: {contact}", font=f_contact, fill=(255, 255, 255))

    img.save(out_card_path)

def main():
    title = "Автосканер Launch X431"
    price = "65 000 ₸"
    subtitle = "Доставка по Костанаю"
    contact = "+77051112233"
    photo = os.path.join(TEMP_DIR, "last_user_photo.jpg")

    card_png = os.path.join(TEMP_DIR, "clean_card.png")
    generate_promo_card(title, price, subtitle, contact, photo, card_png)
    print("[+] Карточка сгенерирована.")

    # Фонетическая адаптация для устранения акцента и заиканий
    speech_text = "Автосканер Лаунч Икс четыреста тридцать один. В наличии в Костанае. Цена шестьдесят пять тысяч тенге. Заказывайте прямо сейчас!"
    
    raw_voice = os.path.join(TEMP_DIR, "voice_raw.mp3")
    filtered_voice = os.path.join(TEMP_DIR, "voice_filtered.wav")

    tts = gTTS(text=speech_text, lang="ru")
    tts.save(raw_voice)

    # Обработка голоса: естественный темп (1.24x), срез гула (highpass) и плотный вокальный компрессор
    subprocess.run([
        "ffmpeg", "-y", "-i", raw_voice,
        "-af", "atempo=1.24,highpass=f=90,equalizer=f=3000:width_type=h:width=1200:g=3,acompressor=threshold=0.1:ratio=4:attack=5:release=50,volume=2.2",
        filtered_voice
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print("[+] Голос обработан и эквализирован.")

    # Сведение аудиодорожки: голос на первом плане, гитара на фоне
    mixed_aac = os.path.join(TEMP_DIR, "clean_mixed.aac")
    subprocess.run([
        "ffmpeg", "-y",
        "-i", filtered_voice,
        "-stream_loop", "-1", "-i", BEAT_FILE,
        "-filter_complex", "[0:a]volume=1.9[v];[1:a]volume=0.20[m];[v][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "[a]", "-c:a", "aac", "-b:a", "192k",
        mixed_aac
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # Точный хронометраж ролика
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mixed_aac],
        stdout=subprocess.PIPE, text=True
    )
    dur = float(res.stdout.strip())
    frames = int(dur * 25)

    out_mp4 = os.path.join(OUT_DIR, "promo_kostanay.mp4")
    subprocess.run([
        "ffmpeg", "-y",
        "-loop", "1", "-t", str(dur), "-i", card_png,
        "-i", mixed_aac,
        "-vf", f"scale=1080:1920,zoompan=z=\x27min(zoom+0.0006,1.04)\x27:x=\x27iw/2-(iw/zoom/2)\x27:y=\x27ih/2-(ih/zoom/2)\x27:d={frames}:s=1080x1920:fps=25,format=yuv420p",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26",
        "-c:a", "copy", "-shortest",
        out_mp4
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"[+] Промо-ролик собран: {out_mp4}")

if __name__ == "__main__":
    main()
