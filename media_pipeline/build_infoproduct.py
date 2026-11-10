#!/usr/bin/env python3
import os, sys, subprocess
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE_DIR = os.path.expanduser("~/AntiVavilon")
TEMP_DIR = os.path.join(BASE_DIR, "media_pipeline/temp")
OUT_DIR = os.path.join(BASE_DIR, "media_pipeline/output")
FONT_FILE = os.path.join(BASE_DIR, "media_pipeline/fonts/Roboto-Bold.ttf")
BEAT_FILE = os.path.join(BASE_DIR, "media_pipeline/commercial_assets/promo_beat.aac")
OUT_VIDEO = os.path.join(OUT_DIR, "promo_course.mp4")

os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

def load_font(size):
    if os.path.exists(FONT_FILE):
        try: return ImageFont.truetype(FONT_FILE, size)
        except Exception: pass
    return ImageFont.load_default()

def create_course_card(title, price, features, contact, cover_path, step=3):
    width, height = 1080, 1920
    img = Image.new("RGB", (width, height), (12, 16, 24))
    draw = ImageDraw.Draw(img)

    f_badge = load_font(38)
    f_title = load_font(62)
    f_feat = load_font(38)
    f_price = load_font(80)
    f_contact = load_font(44)

    # Рамка карточки
    draw.rectangle([35, 50, width - 35, height - 50], outline=(35, 45, 65), width=4)

    # Область обложки курса
    bx1, by1, bx2, by2 = 70, 215, width - 70, 1150
    if cover_path and os.path.exists(cover_path):
        try:
            cov = Image.open(cover_path).convert("RGB")
            fitted = ImageOps.fit(cov, (bx2 - bx1, by2 - by1), method=Image.Resampling.LANCZOS)
            img.paste(fitted, (bx1, by1))
        except Exception:
            draw.rectangle([bx1, by1, bx2, by2], fill=(20, 25, 35))
    else:
        draw.rectangle([bx1, by1, bx2, by2], fill=(20, 25, 35))

    draw.rectangle([bx1, by1, bx2, by2], outline=(50, 65, 88), width=4)

    # Шаг 1: Бейдж и название курса
    if step >= 1:
        draw.rectangle([70, 90, 620, 175], fill=(37, 99, 235))
        draw.text((105, 110), "ОНЛАЙН-ОБУЧЕНИЕ // СТАРТ", font=f_badge, fill=(255, 255, 255))
        draw.text((70, 1190), title[:34], font=f_title, fill=(255, 255, 255))

    # Шаг 2: Программа курса с надежным маркером
    if step >= 2:
        y_pos = 1280
        for item in features:
            draw.text((70, y_pos), f"+ {item.strip()}", font=f_feat, fill=(210, 220, 235))
            y_pos += 60

    # Шаг 3: Стоимость и призыв
    if step >= 3:
        draw.rectangle([70, 1480, 780, 1610], fill=(16, 185, 129))
        draw.text((105, 1500), price, font=f_price, fill=(255, 255, 255))
        draw.line([(70, 1680), (width - 70, 1680)], fill=(45, 55, 75), width=3)
        draw.text((70, 1730), f"Записаться: {contact}", font=f_contact, fill=(255, 255, 255))

    return img

def main():
    title = sys.argv[1] if len(sys.argv) > 1 else "Автодиагностика: Практика"
    price = sys.argv[2] if len(sys.argv) > 2 else "35 000 ₸"
    bullets_raw = sys.argv[3] if len(sys.argv) > 3 else "15 уроков с реальными авто,Схемы и базы кодов ошибок,Сертификат и закрытый чат"
    contact = sys.argv[4] if len(sys.argv) > 4 else "+77051112233"
    cover = os.path.join(TEMP_DIR, "last_user_photo.jpg")

    features = bullets_raw.split(",")

    s1 = os.path.join(TEMP_DIR, "c_s1.png")
    s2 = os.path.join(TEMP_DIR, "c_s2.png")
    s3 = os.path.join(TEMP_DIR, "c_s3.png")

    create_course_card(title, price, features, contact, cover, 1).save(s1)
    create_course_card(title, price, features, contact, cover, 2).save(s2)
    create_course_card(title, price, features, contact, cover, 3).save(s3)

    # Добавляем паузу в начале текста, чтобы голос не стартовал мгновенно в стык
    speech_text = f"... Курс {title}. Полный разбор автодиагностики от А до Я. Доступ навсегда. Цена обучения {price}. Пишите прямо сейчас!"
    raw_voice = os.path.join(TEMP_DIR, "course_raw.mp3")
    proc_voice = os.path.join(TEMP_DIR, "course_proc.wav")

    tts = gTTS(text=speech_text, lang="ru")
    tts.save(raw_voice)

    subprocess.run([
        "ffmpeg", "-y", "-i", raw_voice,
        "-af", "adelay=300|300,atempo=1.20,highpass=f=90,equalizer=f=3200:width_type=h:width=1000:g=3,acompressor=threshold=0.1:ratio=4:attack=5:release=50,volume=2.2",
        proc_voice
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    mixed_audio = os.path.join(TEMP_DIR, "course_mixed.aac")
    subprocess.run([
        "ffmpeg", "-y", "-i", proc_voice,
        "-stream_loop", "-1", "-i", BEAT_FILE,
        "-filter_complex",
        "[0:a]volume=1.9[v];[1:a]volume=0.18,afade=t=in:ss=0:d=0.4[m];[v][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "[a]", "-c:a", "aac", "-b:a", "192k",
        mixed_audio
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mixed_audio],
        stdout=subprocess.PIPE, text=True
    )
    dur = float(res.stdout.strip())
    t1 = 2.6
    t2 = 3.0
    t3 = max(1.0, dur - (t1 + t2))

    cmd_video = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", str(t1), "-i", s1,
        "-loop", "1", "-t", str(t2), "-i", s2,
        "-loop", "1", "-t", str(t3), "-i", s3,
        "-i", mixed_audio,
        "-filter_complex",
        "[0:v][1:v][2:v]concat=n=3:v=1:a=0[vcat];[vcat]scale=1080:1920,format=yuv420p[v]",
        "-map", "[v]", "-map", "3:a",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
        "-c:a", "copy", "-shortest",
        OUT_VIDEO
    ]
    subprocess.run(cmd_video, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"[+] Промо-ролик курса успешно обновлен: {OUT_VIDEO}")

if __name__ == "__main__":
    main()
