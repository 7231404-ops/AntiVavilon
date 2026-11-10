import os, subprocess, json
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "output")
SLIDES_DIR = os.path.join(BASE_DIR, "report_slides")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SLIDES_DIR, exist_ok=True)

speech = "Матрица Антивавилон. Алгоритм ноль плюс ноль равно один. Славянский счёт, буквица и точная арифметика. Система запущена."
raw_voice = os.path.join(OUT_DIR, "matrix_raw.mp3")
audio_path = os.path.join(OUT_DIR, "matrix_clean.mp3")
video_path = os.path.join(OUT_DIR, "promo_radio102.mp4")

gTTS(text=speech, lang="ru", slow=False).save(raw_voice)
subprocess.run([
    "ffmpeg", "-y", "-i", raw_voice,
    "-af", "rubberband=pitch=0.80:tempo=1.0,volume=1.35",
    "-c:a", "libmp3lame", "-b:a", "128k", audio_path
], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
if os.path.exists(raw_voice):
    os.remove(raw_voice)

res = subprocess.run([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", audio_path
], capture_output=True, text=True, check=True)
dur = float(res.stdout.strip())

font_path = os.path.join(BASE_DIR, "fonts", "font.ttf")
if os.path.exists(font_path):
    font_hero = ImageFont.truetype(font_path, 60)
    font_title = ImageFont.truetype(font_path, 34)
    font_body = ImageFont.truetype(font_path, 24)
    font_meta = ImageFont.truetype(font_path, 20)
else:
    df = ImageFont.load_default()
    font_hero, font_title, font_body, font_meta = df, df, df, df

slides = [
    {
        "tag": "МОДУЛЬ 01 // БАЗОВЫЙ АЛГОРИТМ",
        "title": "МАТРИЦА СЧЁТА",
        "hero": "0 + 0 = 1",
        "sub": "ТОЧКА ПЕРЕХОДА И ПРИРОСТА",
        "rows": [
            ("ПРИНЦИП", "Преодоление энтропии системы"),
            ("БАЗИС", "Славянская арифметика и мера"),
            ("СТАТУС", "Рабочий контур верифицирован")
        ]
    },
    {
        "tag": "МОДУЛЬ 02 // САКРАЛЬНЫЙ КОД",
        "title": "БУКВИЦА И АЛГЕБРА",
        "hero": "ОБРАЗНОЕ ПОЛЕ",
        "sub": "СИНТЕЗ СМЫСЛА И ЧИСЛА",
        "rows": [
            ("МЕТОД", "Распаковка глубинных образов"),
            ("ЯДРО", "Древнеславянский счёт"),
            ("СТАТУС", "Генерация формул активна")
        ]
    },
    {
        "tag": "МОДУЛЬ 03 // ЗАЩИТА СИСТЕМЫ",
        "title": "АНТИВАВИЛОН",
        "hero": "АВТОНОМНЫЙ УЗЕЛ",
        "sub": "ФИЛЬТРАЦИЯ ЦИФРОВОГО ШУМА",
        "rows": [
            ("УЗЕЛ", "Локальный инкогнито-контур A18"),
            ("СЕТЬ", "Контрольный шлюз Telegram"),
            ("СТАТУС", "Полный суверенитет данных")
        ]
    }
]

W, H = 720, 1280
for i, s in enumerate(slides, 1):
    img = Image.new("RGB", (W, H), (11, 15, 25))
    draw = ImageDraw.Draw(img)

    draw.text((45, 60), "АНТИВАВИЛОН // ЦИФРОВОЙ КОНТУР", font=font_meta, fill=(100, 116, 139))
    draw.text((W - 170, 60), f"СЛАЙД {i}/3", font=font_meta, fill=(56, 189, 248))
    draw.line([45, 95, W - 45, 95], fill=(30, 41, 59), width=2)

    c1_y1, c1_y2 = 130, 470
    draw.rounded_rectangle([45, c1_y1, W - 45, c1_y2], radius=18, fill=(17, 24, 39), outline=(37, 99, 235), width=2)
    draw.text((70, c1_y1 + 25), s["tag"], font=font_meta, fill=(56, 189, 248))
    draw.text((70, c1_y1 + 65), s["title"], font=font_title, fill=(241, 245, 249))
    draw.text((70, c1_y1 + 130), s["hero"], font=font_hero, fill=(56, 189, 248))
    draw.text((70, c1_y1 + 235), s["sub"], font=font_body, fill=(148, 163, 184))

    c2_y1, c2_y2 = 505, 920
    draw.rounded_rectangle([45, c2_y1, W - 45, c2_y2], radius=18, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
    draw.text((70, c2_y1 + 25), "ПАРАМЕТРЫ МАТРИЦЫ", font=font_meta, fill=(148, 163, 184))
    draw.line([70, c2_y1 + 60, W - 70, c2_y1 + 60], fill=(30, 41, 59), width=1)

    row_y = c2_y1 + 80
    for label, val in s["rows"]:
        draw.text((70, row_y), f"• {label}:", font=font_body, fill=(56, 189, 248))
        draw.text((70, row_y + 34), f"  {val}", font=font_body, fill=(226, 232, 240))
        row_y += 90

    draw.text((45, 980), "СТАТУС: КОНТУР АКТИВЕН // СЕРГЕЙ ПЕТРОВИЧ", font=font_meta, fill=(100, 116, 139))
    draw.line([45, 1015, W - 45, 1015], fill=(30, 41, 59), width=1)

    img.save(os.path.join(SLIDES_DIR, f"matrix_slide_{i}.png"), optimize=True)

slide_time = round(dur / len(slides), 2)
concat_file = os.path.join(SLIDES_DIR, "matrix_concat.txt")
lines = []
nl = chr(10)
for i in range(1, len(slides) + 1):
    lines.append(f"file '{os.path.join(SLIDES_DIR, f'matrix_slide_{i}.png')}'" + nl)
    lines.append(f"duration {slide_time}" + nl)
lines.append(f"file '{os.path.join(SLIDES_DIR, f'matrix_slide_{len(slides)}.png')}'" + nl)

with open(concat_file, "w", encoding="utf-8") as f:
    f.writelines(lines)

subprocess.run([
    "ffmpeg", "-y",
    "-f", "concat", "-safe", "0", "-i", concat_file,
    "-i", audio_path,
    "-map", "0:v:0", "-map", "1:a:0",
    "-vf", "fps=25,format=yuv420p",
    "-c:v", "libx264", "-preset", "ultrafast",
    "-threads", "1",
    "-c:a", "aac", "-b:a", "96k",
    "-shortest",
    video_path
], check=True)

env_path = os.path.expanduser("~/AntiVavilon/.control_channel.env")
bot_token = ""
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                bot_token = line.split("=", 1)[1].strip().strip('"').strip("'")
                break

if bot_token:
    caption = (
        "📊 *МАТРИЦА АНТИВАВИЛОН // ЭТАЛОННАЯ СБОРКА*\n\n"
        "• Алгоритм: 0 + 0 = 1\n"
        "• Буквица и славянский счёт\n"
        "• Вёрстка: Плотная, без слепых зон\n"
        "• Статус узла: АКТИВЕН"
    )
    cmd = [
        "curl", "-s", "-X", "POST", f"https://api.telegram.org/bot{bot_token}/sendVideo",
        "-F", "chat_id=1853566764",
        "-F", f"video=@{video_path}",
        "-F", f"caption={caption}",
        "-F", "parse_mode=Markdown"
    ]
    subprocess.run(cmd, check=True)
    print("\n[+] Готово: новое видео отправлено в канал.")
