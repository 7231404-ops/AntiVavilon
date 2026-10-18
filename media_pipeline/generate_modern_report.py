#!/usr/bin/env python3
import os
import sys
import subprocess
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "output")
SLIDES_DIR = os.path.join(BASE_DIR, "report_slides")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SLIDES_DIR, exist_ok=True)

AUDIO_FILE = os.path.join(OUT_DIR, "report_voice.mp3")
VIDEO_FILE = os.path.join(OUT_DIR, "radio102_announcer_promo.mp4")

SPEECH_TEXT = (
    "Разбор матрицы имени Сергей. "
    "Буквенный состав: С девятнадцать, Е шесть, Р восемнадцать, Г четыре, Е шесть, Й одиннадцать. "
    "Сумма числовых кодов равна шестидесяти четырём. "
    "Числовой корень имени единица. "
    "Доминирующий код матрицы шесть. Матрица верифицирована."
)

def get_fonts():
    font_paths = [
        ("/system/fonts/Roboto-Bold.ttf", "/system/fonts/Roboto-Regular.ttf"),
        ("/system/fonts/DroidSans-Bold.ttf", "/system/fonts/DroidSans.ttf"),
    ]
    for bold_p, reg_p in font_paths:
        if os.path.exists(bold_p) and os.path.exists(reg_p):
            return {
                "hero": ImageFont.truetype(bold_p, 105),
                "title": ImageFont.truetype(bold_p, 56),
                "subtitle": ImageFont.truetype(reg_p, 36),
                "meta": ImageFont.truetype(bold_p, 26),
                "tag": ImageFont.truetype(bold_p, 30)
            }
    def_font = ImageFont.load_default()
    return {"hero": def_font, "title": def_font, "subtitle": def_font, "meta": def_font, "tag": def_font}

def make_audio():
    print("[1/3] Синтез речи...")
    audio_ready = False
    try:
        cmd = ["edge-tts", "--voice", "ru-RU-DmitryNeural", "--text", SPEECH_TEXT, "--write-media", AUDIO_FILE]
        res = subprocess.run(cmd, capture_output=True, timeout=15)
        if res.returncode == 0 and os.path.exists(AUDIO_FILE) and os.path.getsize(AUDIO_FILE) > 5000:
            print("[+] Озвучка: Edge-TTS (ru-RU-DmitryNeural)")
            audio_ready = True
    except Exception:
        pass

    if not audio_ready:
        print("[!] Переключение на gTTS...")
        from gtts import gTTS
        tts = gTTS(text=SPEECH_TEXT, lang="ru", slow=False)
        tts.save(AUDIO_FILE)
        print("[+] Озвучка: gTTS")

    probe_cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", AUDIO_FILE
    ]
    res = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
    duration = float(res.stdout.strip())
    print(f"[+] Длительность дорожки: {duration:.2f} сек.")
    return duration

def draw_card(index, total_slides, tag_text, title_text, hero_text, details_list, fonts):
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), color=(10, 14, 23)) # Глубокий премиальный navy-black
    draw = ImageDraw.Draw(img)

    # 1. Внешняя рамка
    draw.rounded_rectangle([40, 40, W - 40, H - 40], radius=24, outline=(30, 41, 59), width=3)

    # 2. Шапка
    draw.text((80, 90), "CITADEL A18 // АНАЛИЗАТОР МАТРИЦЫ ИМЕНИ", font=fonts["meta"], fill=(100, 116, 139))
    draw.line([80, 140, W - 80, 140], fill=(30, 41, 59), width=2)

    # 3. Бейдж категории
    draw.rounded_rectangle([80, 240, 80 + 360, 310], radius=10, fill=(30, 58, 138))
    draw.text((105, 255), tag_text.upper(), font=fonts["tag"], fill=(147, 197, 253))

    # 4. Заголовок карточки
    draw.text((80, 370), title_text, font=fonts["title"], fill=(248, 250, 252))

    # 5. Главная плашка значения (Hero Card)
    draw.rounded_rectangle([80, 540, W - 80, 920], radius=20, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
    draw.rectangle([80, 540, 94, 920], fill=(59, 130, 246)) # Акцентная линия
    draw.text((130, 660), hero_text, font=fonts["hero"], fill=(56, 189, 248))

    # 6. Детальные пункты списка с подсветкой цифр
    y_detail = 1040
    for line in details_list:
        draw.text((80, y_detail), line, font=fonts["subtitle"], fill=(203, 213, 225))
        y_detail += 70

    # 7. Индикатор прогресса (5 сегментов)
    bar_y = H - 240
    gap = 16
    bar_width = (W - 160 - ((total_slides - 1) * gap)) / total_slides
    for i in range(total_slides):
        x0 = 80 + i * (bar_width + gap)
        x1 = x0 + bar_width
        color = (56, 189, 248) if i < index else (30, 41, 59)
        draw.rounded_rectangle([x0, bar_y, x1, bar_y + 12], radius=6, fill=color)

    # 8. Футер
    draw.text((80, H - 190), "АНТИВАВИЛОН // ДЕТЕРМИНИРОВАННЫЙ РАСЧЕТ", font=fonts["meta"], fill=(100, 116, 139))
    draw.text((W - 270, H - 190), f"ЭТАП {index} ИЗ {total_slides}", font=fonts["meta"], fill=(148, 163, 184))

    path = os.path.join(SLIDES_DIR, f"slide_{index}.png")
    img.save(path)

def generate_slides():
    print("[2/3] Отрисовка 5 экранов бренд-шаблона...")
    fonts = get_fonts()
    total = 5
    draw_card(1, total, "ЭКРАН 1 // ВХОД", "АНАЛИЗ ИМЕНИ", "СЕРГЕЙ", 
              ["• Структура: 6 знаков", "• Алфавитный канон 1..33", "• Инициализация матрицы"], fonts)
    
    draw_card(2, total, "ЭКРАН 2 // БУКВЫ", "БУКВЕННЫЙ РЯД", "С=19  Е=6  Р=18", 
              ["• С=19, Е=6, Р=18, Г=4, Е=6, Й=11", "• Позиционный вес каждой буквы", "• Фиксация числового кода"], fonts)
    
    draw_card(3, total, "ЭКРАН 3 // СУММА", "ЧИСЛО ИМЕНИ", "СУММА = 64", 
              ["• 19 + 6 + 18 + 4 + 6 + 11 = 64", "• Базовый энергетический вес", "• Подготовка к редукции"], fonts)
    
    draw_card(4, total, "ЭКРАН 4 // КОРЕНЬ", "СВЕРТКА КОРНЯ", "КОРЕНЬ: 1", 
              ["• 6 + 4 = 10", "• 1 + 0 = 1", "• Архетип: Инициатор / Основа"], fonts)
    
    draw_card(5, total, "ЭКРАН 5 // ИТОГ", "МАТРИЧНЫЙ ИТОГ", "64  ->  1", 
              ["• Доминанта: 6 (повтор x2)", "• Структура: Устойчивая", "• Статус: ВЕРИФИЦИРОВАНО"], fonts)

def assemble_video(audio_duration):
    print("[3/3] Сборка видеоряда с плавными переходами (xfade)...")
    total_slides = 5
    fade_dur = 0.4
    
    # Расчет длительности каждого слайда с учетом переходов
    slide_dur = (audio_duration + (total_slides - 1) * fade_dur) / total_slides
    t_str = f"{slide_dur:.2f}"
    
    inputs = []
    for i in range(1, total_slides + 1):
        inputs.extend(["-loop", "1", "-t", t_str, "-i", os.path.join(SLIDES_DIR, f"slide_{i}.png")])
    inputs.extend(["-i", AUDIO_FILE])
    
    # Формируем цепочку xfade переходов
    # offset_i = (i * slide_dur) - (i * fade_dur)
    f_parts = []
    prev_v = "[0:v]"
    cur_offset = slide_dur - fade_dur
    for i in range(1, total_slides):
        next_v = f"[{i}:v]"
        out_v = f"[v{i}]" if i < total_slides - 1 else "[v]"
        f_parts.append(f"{prev_v}{next_v}xfade=transition=fade:duration={fade_dur}:offset={cur_offset:.2f}{out_v}")
        prev_v = f"[v{i}]"
        cur_offset += slide_dur - fade_dur
        
    filter_complex = ";".join(f_parts)
    
    cmd = [
        "ffmpeg", "-y"
    ] + inputs + [
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", f"{total_slides}:a",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", VIDEO_FILE
    ]
    
    subprocess.run(cmd, check=True)
    
    # Очистка временных PNG-слайдов
    for f in os.listdir(SLIDES_DIR):
        if f.endswith(".png"):
            try: os.remove(os.path.join(SLIDES_DIR, f))
            except: pass
            
    mb = os.path.getsize(VIDEO_FILE) / (1024 * 1024)
    print(f"[УСПЕШНО] Видео с плавными переходами собрано: {VIDEO_FILE} ({mb:.2f} MB)")

if __name__ == "__main__":
    dur = make_audio()
    generate_slides()
    assemble_video(dur)
