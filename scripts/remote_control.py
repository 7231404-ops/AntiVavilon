#!/usr/bin/env python3
import os
import sys
import time
import json
import subprocess
import urllib.request
import urllib.error
import re
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE_DIR = os.path.expanduser("~/AntiVavilon")
TOKEN_FILE = os.path.join(BASE_DIR, "data/bot_token.txt")
ALLOWED_CHAT_ID = 1853566764
TEMP_DIR = os.path.join(BASE_DIR, "media_pipeline/temp")
OUT_DIR = os.path.join(BASE_DIR, "media_pipeline/output")
LAST_PHOTO = os.path.join(TEMP_DIR, "last_user_photo.jpg")
BEAT_FILE = os.path.join(BASE_DIR, "media_pipeline/commercial_assets/promo_beat.aac")
FONT_FILE = os.path.join(BASE_DIR, "media_pipeline/fonts/Roboto-Bold.ttf")
OUT_VIDEO = os.path.join(OUT_DIR, "promo_kostanay.mp4")

os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

if not os.path.exists(TOKEN_FILE):
    print(f"Ошибка: Файл с токеном не найден по пути {TOKEN_FILE}")
    sys.exit(1)

with open(TOKEN_FILE, "r", encoding="utf-8") as fe:
    BOT_TOKEN = fe.read().strip()

API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

def api_call(method, payload):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=35) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise e
    except Exception as e:
        print(f"Ошибка сети: {e}")
        return None

def send_msg(chat_id, text):
    return api_call("sendMessage", {"chat_id": chat_id, "text": text, "parse_mode": "HTML"})

def load_font(size):
    if os.path.exists(FONT_FILE):
        try:
            return ImageFont.truetype(FONT_FILE, size)
        except Exception:
            pass
    return ImageFont.load_default()

def draw_bullet(draw, x, y, size=14, color=(16, 185, 129)):
    draw.ellipse([x, y, x + size, y + size], fill=color)

def create_card_frame(title, price, subtitle, bullets, contact, is_course=False, step=3):
    width, height = 1080, 1920
    img = Image.new("RGB", (width, height), (14, 18, 25))
    draw = ImageDraw.Draw(img)

    f_badge = load_font(38)
    f_title = load_font(64)
    f_sub = load_font(42)
    f_price = load_font(84)
    f_item = load_font(38)
    f_contact = load_font(44)

    draw.rectangle([35, 50, width - 35, height - 50], outline=(40, 50, 70), width=4)

    bx1, by1, bx2, by2 = 70, 215, width - 70, 1180
    if os.path.exists(LAST_PHOTO):
        try:
            ph = Image.open(LAST_PHOTO).convert("RGB")
            fitted = ImageOps.fit(ph, (bx2 - bx1, by2 - by1), method=Image.Resampling.LANCZOS)
            img.paste(fitted, (bx1, by1))
        except Exception:
            draw.rectangle([bx1, by1, bx2, by2], fill=(22, 27, 38))
    else:
        draw.rectangle([bx1, by1, bx2, by2], fill=(22, 27, 38))

    draw.rectangle([bx1, by1, bx2, by2], outline=(55, 68, 92), width=4)

    if step >= 1:
        badge_color = (37, 99, 235) if is_course else (225, 29, 72)
        badge_text = "ОНЛАЙН-ОБУЧЕНИЕ // КУРС" if is_course else "ОРИГИНАЛ // В НАЛИЧИИ"
        draw.rectangle([70, 90, 640, 175], fill=badge_color)
        draw.text((100, 110), badge_text, font=f_badge, fill=(255, 255, 255))
        draw.text((70, 1220), title[:32], font=f_title, fill=(255, 255, 255))

    if step >= 2:
        draw.text((70, 1305), subtitle[:44], font=f_sub, fill=(160, 174, 192))

    if step >= 3:
        draw.rectangle([70, 1375, 760, 1495], fill=(16, 185, 129))
        draw.text((105, 1390), price, font=f_price, fill=(255, 255, 255))

        y_cur = 1530
        for b in bullets[:2]:
            draw_bullet(draw, 72, y_cur + 10, size=16, color=(16, 185, 129))
            draw.text((105, y_cur), b.strip()[:42], font=f_item, fill=(230, 235, 245))
            y_cur += 65

        draw.line([(70, 1700), (width - 70, 1700)], fill=(45, 55, 75), width=3)
        lead_text = "Записаться" if is_course else "Заказ / WhatsApp"
        draw.text((70, 1740), f"{lead_text}: {contact}", font=f_contact, fill=(255, 255, 255))

    return img

def render_promo_pipeline(title, price, subtitle, bullets, contact, is_course=False):
    s1 = os.path.join(TEMP_DIR, "ps1.png")
    s2 = os.path.join(TEMP_DIR, "ps2.png")
    s3 = os.path.join(TEMP_DIR, "ps3.png")

    create_card_frame(title, price, subtitle, bullets, contact, is_course, 1).save(s1)
    create_card_frame(title, price, subtitle, bullets, contact, is_course, 2).save(s2)
    create_card_frame(title, price, subtitle, bullets, contact, is_course, 3).save(s3)

    clean_title = re.sub(r'^(курс|обучение)\s+', '', title.strip(), flags=re.IGNORECASE)

    if is_course:
        speech = f"... Обучающий курс {clean_title}. Доступ навсегда. Стоимость {price}. Пишите прямо сейчас!"
    else:
        speech = f"... Автосканер {clean_title}. В наличии в городе Костанай. Цена {price}. Заказывайте прямо сейчас!"

    raw_v = os.path.join(TEMP_DIR, "p_raw.mp3")
    proc_v = os.path.join(TEMP_DIR, "p_proc.wav")

    tts = gTTS(text=speech, lang="ru")
    tts.save(raw_v)

    subprocess.run([
        "ffmpeg", "-y", "-i", raw_v,
        "-af", "adelay=300|300,atempo=1.20,highpass=f=90,equalizer=f=3200:width_type=h:width=1000:g=3,acompressor=threshold=0.1:ratio=4:attack=5:release=50,volume=2.2",
        proc_v
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    mixed_a = os.path.join(TEMP_DIR, "p_mix.aac")
    subprocess.run([
        "ffmpeg", "-y", "-i", proc_v,
        "-stream_loop", "-1", "-i", BEAT_FILE,
        "-filter_complex",
        "[0:a]volume=1.9[v];[1:a]volume=0.18,afade=t=in:ss=0:d=0.4[m];[v][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "[a]", "-c:a", "aac", "-b:a", "192k",
        mixed_a
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # Фиксируем ровно по 2 секунды на каждый кадр (итого 6 секунд)
    t1 = 2.0
    t2 = 2.0
    t3 = 2.0

    filter_complex = (
        "[0:v]scale=1080:1920,zoompan=z='min(zoom+0.0015,1.15)':d=1:s=1080x1920:fps=30[v0];"
        "[1:v]scale=1080:1920,zoompan=z='min(zoom+0.0015,1.15)':d=1:s=1080x1920:fps=30[v1];"
        "[2:v]scale=1080:1920,zoompan=z='min(zoom+0.0015,1.15)':d=1:s=1080x1920:fps=30[v2];"
        "[v0][v1][v2]concat=n=3:v=1:a=0,format=yuv420p[v]"
    )

    cmd_v = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", str(t1), "-i", s1,
        "-loop", "1", "-t", str(t2), "-i", s2,
        "-loop", "1", "-t", str(t3), "-i", s3,
        "-i", mixed_a,
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "3:a",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
        "-c:a", "copy", "-shortest", "-t", "6",
        OUT_VIDEO
    ]
    subprocess.run(cmd_v, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    try:
        subprocess.run(["bash", os.path.join(BASE_DIR, "scripts/export_to_gallery.sh")], check=False)
    except Exception:
        pass

def parse_and_run(text):
    parts = [p.strip() for p in text.split("//")]
    title = parts[0] if len(parts) > 0 and parts[0] else "Товар"
    price = parts[1] if len(parts) > 1 and parts[1] else "Цена по запросу"
    sub = parts[2] if len(parts) > 2 and parts[2] else "В наличии"
    contact = parts[3] if len(parts) > 3 and parts[3] else "+77051112233"

    is_course = any(w in title.lower() or w in sub.lower() for w in ["курс", "обучение", "инфо", "урок", "эксперт"])
    if is_course:
        bullets = ["15 уроков с практикой", "Доступ в закрытый чат"]
    else:
        bullets = ["Полная компьютерная диагностика", "Доставка по Костанаю и самовывоз"]

    render_promo_pipeline(title, price, sub, bullets, contact, is_course)
    subprocess.run(["python3", os.path.join(BASE_DIR, "scripts/push_commercial_tg.py")], check=False)

def main():
    offset = 0
    print("Бот запущен. Ожидание сообщений...")
    while True:
        try:
            updates = api_call("getUpdates", {"offset": offset, "timeout": 20})
            if updates and updates.get("ok"):
                for upd in updates.get("result", []):
                    offset = upd["update_id"] + 1
                    msg = upd.get("message", {})
                    cid = msg.get("chat", {}).get("id")
                    
                    if cid == ALLOWED_CHAT_ID:
                        if "photo" in msg:
                            finfo = api_call("getFile", {"file_id": msg["photo"][-1]["file_id"]})
                            if finfo and finfo.get("ok"):
                                dl_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{finfo['result']['file_path']}"
                                urllib.request.urlretrieve(dl_url, LAST_PHOTO)
                                caption = msg.get("caption", "")
                                
                                if "//" in caption:
                                    send_msg(cid, "⏳ <b>Генерирую видео...</b>")
                                    try:
                                        parse_and_run(caption)
                                        send_msg(cid, "✅ <b>Готово! Видео сгенерировано и сохранено.</b>")
                                    except subprocess.CalledProcessError as e:
                                        send_msg(cid, f"❌ <b>Ошибка FFmpeg.</b> Проверьте наличие музыки, шрифтов и фото.")
                                        print(f"FFmpeg Error: {e}")
                                    except Exception as e:
                                        send_msg(cid, f"❌ <b>Ошибка генерации:</b> {str(e)}")
                                        print(f"Error: {e}")
                                else:
                                    send_msg(cid, "⚠️ <b>Ошибка формата.</b> Разделите текст двойным слешем //")

        except urllib.error.HTTPError as e:
            if e.code == 409:
                print("409 Conflict: Удаляю вебхук и переподключаюсь...")
                try:
                    api_call("deleteWebhook", {})
                except:
                    pass
                time.sleep(2)
            else:
                print(f"HTTP Ошибка: {e}")
                time.sleep(5)
        except Exception as e:
            print(f"Глобальная ошибка: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
