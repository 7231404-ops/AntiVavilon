#!/usr/bin/env python3
import os
import sys
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "media_pipeline/output")
TEMP_DIR = os.path.join(BASE_DIR, "media_pipeline/temp")
FONT_FILE = os.path.join(BASE_DIR, "media_pipeline/fonts/Roboto-Bold.ttf")
BEAT_FILE = os.path.join(BASE_DIR, "media_pipeline/commercial_assets/promo_beat.aac")

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

def load_font(size):
    if os.path.exists(FONT_FILE):
        try:
            return ImageFont.truetype(FONT_FILE, size)
        except Exception:
            pass
    return ImageFont.load_default()

def generate_promo_card(title, price, subtitle, contact, photo_input_path=None, out_card_path=None):
    width, height = 1080, 1920
    img = Image.new("RGB", (width, height), (16, 20, 28))
    draw = ImageDraw.Draw(img)

    f_badge = load_font(42)
    f_title = load_font(68)
    f_sub = load_font(44)
    f_price = load_font(84)
    f_contact = load_font(46)

    draw.rectangle([35, 50, width - 35, height - 50], outline=(45, 55, 75), width=4)
    draw.rectangle([70, 90, 580, 180], fill=(225, 29, 72))
    draw.text((100, 110), "В НАЛИЧИИ // ТОП", font=f_badge, fill=(255, 255, 255))

    box_x1, box_y1, box_x2, box_y2 = 70, 220, width - 70, 1220
    box_w = box_x2 - box_x1
    box_h = box_y2 - box_y1

    if photo_input_path and os.path.exists(photo_input_path):
        try:
            user_photo = Image.open(photo_input_path).convert("RGB")
            fitted = ImageOps.fit(user_photo, (box_w, box_h), method=Image.Resampling.LANCZOS)
            img.paste(fitted, (box_x1, box_y1))
        except Exception:
            draw.rectangle([box_x1, box_y1, box_x2, box_y2], fill=(25, 30, 42))
    else:
        draw.rectangle([box_x1, box_y1, box_x2, box_y2], fill=(25, 30, 42))

    draw.rectangle([box_x1, box_y1, box_x2, box_y2], outline=(55, 68, 92), width=4)

    draw.text((70, 1260), title[:30], font=f_title, fill=(255, 255, 255))
    draw.text((70, 1355), subtitle[:42], font=f_sub, fill=(160, 174, 192))

    draw.rectangle([70, 1440, 780, 1580], fill=(16, 185, 129))
    draw.text((105, 1465), price, font=f_price, fill=(255, 255, 255))

    draw.line([(70, 1680), (width - 70, 1680)], fill=(45, 55, 75), width=3)
    draw.text((70, 1715), "• Костанай // Доставка и самовывоз", font=f_contact, fill=(200, 210, 225))
    draw.text((70, 1785), f"• Заказ: {contact}", font=f_contact, fill=(255, 255, 255))

    img.save(out_card_path)
    return out_card_path

def get_audio_duration(file_path):
    try:
        cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", file_path]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, text=True)
        return float(res.stdout.strip())
    except Exception:
        return 6.0

def render_commercial_video(title, price, subtitle, contact, photo_path=None, voice_path=None, filename="promo_kostanay.mp4"):
    card_path = os.path.join(OUT_DIR, "temp_card.png")
    generate_promo_card(title, price, subtitle, contact, photo_input_path=photo_path, out_card_path=card_path)

    out_video = os.path.join(OUT_DIR, filename)

    if voice_path and os.path.exists(voice_path):
        voice_dur = get_audio_duration(voice_path)
        total_dur = max(int(voice_dur + 1.5), 6)
        total_frames = total_dur * 25

        filter_complex = (
            f"[0:v]scale=1080:1920,zoompan=z='min(zoom+0.0005,1.04)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s=1080x1920:fps=25,format=yuv420p[v];"
            "[1:a]volume=0.22[music];"
            "[2:a]volume=1.5,highpass=f=120,lowpass=f=7500[voice];"
            "[music][voice]amix=inputs=2:duration=first:dropout_transition=2[a]"
        )
        cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", card_path,
            "-stream_loop", "-1", "-i", BEAT_FILE,
            "-i", voice_path,
            "-filter_complex", filter_complex,
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26",
            "-c:a", "aac", "-b:a", "128k",
            "-t", str(total_dur),
            out_video
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", card_path,
            "-stream_loop", "-1", "-i", BEAT_FILE,
            "-vf", "scale=1080:1920,zoompan=z='min(zoom+0.0006,1.04)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s=1080x1920:fps=25,format=yuv420p",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "26",
            "-c:a", "aac", "-b:a", "128k",
            "-t", "6",
            out_video
        ]

    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    if os.path.exists(card_path):
        os.remove(card_path)
    return out_video

if __name__ == "__main__":
    t = sys.argv[1] if len(sys.argv) > 1 else "Автосканер Launch X431"
    p = sys.argv[2] if len(sys.argv) > 2 else "65 000 ₸"
    s = sys.argv[3] if len(sys.argv) > 3 else "Доставка по Костанаю"
    c = sys.argv[4] if len(sys.argv) > 4 else "+77051112233"
    ph = sys.argv[5] if len(sys.argv) > 5 else None
    vp = sys.argv[6] if len(sys.argv) > 6 else None

    res = render_commercial_video(t, p, s, c, photo_path=ph, voice_path=vp)
    print(f"[+] Готово: {res}")
