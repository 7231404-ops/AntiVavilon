#!/usr/bin/env python3
import os
import sys
import gc
import subprocess
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "output")
SLIDES_DIR = os.path.join(BASE_DIR, "report_slides")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SLIDES_DIR, exist_ok=True)

ALPHABET = {
    "А": 1, "Б": 2, "В": 3, "Г": 4, "Д": 5, "Е": 6, "Ё": 7, "Ж": 8, "З": 9,
    "И": 10, "Й": 11, "К": 12, "Л": 13, "М": 14, "Н": 15, "О": 16, "П": 17, "Р": 18,
    "С": 19, "Т": 20, "У": 21, "Ф": 22, "Х": 23, "Ц": 24, "Ч": 25, "Ш": 26, "Щ": 27,
    "Ъ": 28, "Ы": 29, "Ь": 30, "Э": 31, "Ю": 32, "Я": 33
}

def calculate_name_matrix(raw_name: str):
    name = "".join([c for c in raw_name.upper() if c in ALPHABET])
    if not name:
        return None

    letter_vals = [(ch, ALPHABET[ch]) for ch in name]
    total_sum = sum(v for _, v in letter_vals)

    current = total_sum
    steps = []
    while current > 9:
        digits = [int(d) for d in str(current)]
        next_val = sum(digits)
        step_expr = " + ".join(str(d) for d in digits)
        steps.append(f"{step_expr} = {next_val}")
        current = next_val
    root = current

    counts = Counter(ch for ch, _ in letter_vals)
    most_common = counts.most_common(1)[0]
    dominant_str = f"{most_common[0]} (повтор x{most_common[1]})" if most_common[1] > 1 else f"{letter_vals[0][0]} (стартовая)"

    return {
        "name": name,
        "len": len(name),
        "letter_vals": letter_vals,
        "total_sum": total_sum,
        "reduction_steps": steps,
        "root": root,
        "dominant": dominant_str
    }

def get_fonts():
    local_f = os.path.expanduser("~/AntiVavilon/fonts/font.ttf")
    if os.path.exists(local_f):
        return {
            "hero": ImageFont.truetype(local_f, 58),
            "title": ImageFont.truetype(local_f, 38),
            "subtitle": ImageFont.truetype(local_f, 26),
            "meta": ImageFont.truetype(local_f, 20),
            "tag": ImageFont.truetype(local_f, 22)
        }
    font_paths = [
        ("/system/fonts/Roboto-Bold.ttf", "/system/fonts/Roboto-Regular.ttf"),
        ("/system/fonts/DroidSans-Bold.ttf", "/system/fonts/DroidSans.ttf"),
    ]
    for bold_p, reg_p in font_paths:
        if os.path.exists(bold_p) and os.path.exists(reg_p):
            return {
                "hero": ImageFont.truetype(bold_p, 58),
                "title": ImageFont.truetype(bold_p, 38),
                "subtitle": ImageFont.truetype(reg_p, 26),
                "meta": ImageFont.truetype(bold_p, 20),
                "tag": ImageFont.truetype(bold_p, 22)
            }
    def_font = ImageFont.load_default()
    return {"hero": def_font, "title": def_font, "subtitle": def_font, "meta": def_font, "tag": def_font}

def draw_card(index, total_slides, tag_text, title_text, hero_text, details_list, fonts, name):
    W, H = 720, 1280
    img = Image.new("RGB", (W, H), color=(10, 14, 23))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle([25, 25, W - 25, H - 25], radius=16, outline=(30, 41, 59), width=2)
    draw.text((50, 60), f"CITADEL A18 // МАТРИЦА: {name}", font=fonts["meta"], fill=(100, 116, 139))
    draw.line([50, 95, W - 50, 95], fill=(30, 41, 59), width=2)

    draw.rounded_rectangle([50, 160, 50 + 260, 210], radius=8, fill=(30, 58, 138))
    draw.text((65, 172), tag_text.upper(), font=fonts["tag"], fill=(147, 197, 253))

    draw.text((50, 250), title_text, font=fonts["title"], fill=(248, 250, 252))

    draw.rounded_rectangle([50, 360, W - 50, 620], radius=16, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
    draw.rectangle([50, 360, 60, 620], fill=(59, 130, 246))

    draw.text((85, 455), hero_text, font=fonts["hero"], fill=(56, 189, 248))

    y_detail = 700
    for line in details_list:
        draw.text((50, y_detail), line, font=fonts["subtitle"], fill=(203, 213, 225))
        y_detail += 50

    bar_y = H - 160
    gap = 10
    bar_width = (W - 100 - ((total_slides - 1) * gap)) / total_slides
    for i in range(total_slides):
        x0 = 50 + i * (bar_width + gap)
        x1 = x0 + bar_width
        color = (56, 189, 248) if i < index else (30, 41, 59)
        draw.rounded_rectangle([x0, bar_y, x1, bar_y + 8], radius=4, fill=color)

    draw.text((50, H - 120), "АНТИВАВИЛОН // ДЕТЕРМИНИРОВАННЫЙ РАСЧЕТ", font=fonts["meta"], fill=(100, 116, 139))
    draw.text((W - 180, H - 120), f"ЭТАП {index} ИЗ {total_slides}", font=fonts["meta"], fill=(148, 163, 184))

    path = os.path.join(SLIDES_DIR, f"slide_{index}.png")
    img.save(path, optimize=True)
    del img, draw
    gc.collect()

def generate_video_for_name(raw_name: str):
    matrix = calculate_name_matrix(raw_name)
    if not matrix:
        return None, None

    name = matrix["name"]
    audio_path = os.path.join(OUT_DIR, "voice_" + name + ".mp3")
    video_path = os.path.join(OUT_DIR, "matrix_" + name + ".mp4")

    speech_text = (
        "Разбор матрицы имени " + name.capitalize() + ". "
        "Буквенный состав: " + str(len(name)) + " букв. "
        "Сумма кодов равна " + str(matrix["total_sum"]) + ". "
        "Корень имени: " + str(matrix["root"]) + ". "
        "Доминанта: " + str(matrix["dominant"]) + ". Расчёт завершён."
    )

    from gtts import gTTS
    raw_voice = audio_path + ".raw.mp3"
    gTTS(text=speech_text, lang="ru", slow=False).save(raw_voice)

    pitch_cmd = [
        "ffmpeg", "-y", "-i", raw_voice,
        "-af", "rubberband=pitch=0.76:tempo=1.0,volume=1.3",
        "-c:a", "libmp3lame", "-b:a", "128k",
        audio_path
    ]
    subprocess.run(pitch_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(raw_voice):
        os.remove(raw_voice)

    probe_cmd = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", audio_path
    ]
    res = subprocess.run(probe_cmd, capture_output=True, text=True, check=True)
    audio_dur = float(res.stdout.strip())

    fonts = get_fonts()
    total = 5

    pairs_all = ", ".join([ch + "=" + str(v) for ch, v in matrix["letter_vals"]])
    reduction_str = " -> ".join(matrix["reduction_steps"]) if matrix["reduction_steps"] else str(matrix["total_sum"])

    draw_card(1, total, "ЭКРАН 1 // ВХОД", "АНАЛИЗ ИМЕНИ", name,
              ["• Символов: " + str(matrix["len"]), "• Алфавитный канон 1..33", "• Инициализация матрицы"], fonts, name)

    draw_card(2, total, "ЭКРАН 2 // БУКВЫ", "БУКВЕННЫЙ РЯД", pairs_all if len(pairs_all) <= 18 else pairs_all[:18] + "...",
              ["• " + pairs_all, "• Вес каждой буквы", "• Фиксация числовых кодов"], fonts, name)

    draw_card(3, total, "ЭКРАН 3 // СУММА", "ЧИСЛО ИМЕНИ", "СУММА = " + str(matrix["total_sum"]),
              ["• Базовый вес: " + str(matrix["total_sum"]), "• Матричный суммарный код", "• Переход к редукции"], fonts, name)

    draw_card(4, total, "ЭКРАН 4 // КОРЕНЬ", "СВЕРТКА КОРНЯ", "КОРЕНЬ: " + str(matrix["root"]),
              ["• Шаги: " + reduction_str, "• Итоговый корень: " + str(matrix["root"]), "• Архетип структуры"], fonts, name)

    draw_card(5, total, "ЭКРАН 5 // ИТОГ", "МАТРИЧНЫЙ ИТОГ", str(matrix["total_sum"]) + "  ->  " + str(matrix["root"]),
              ["• Доминанта: " + str(matrix["dominant"]), "• Баланс структуры: Устойчивый", "• Статус: ВЕРИФИЦИРОВАНО"], fonts, name)

    # Рассчитываем точное время слайда (делим длительность звука строго на 5 частей)
    concat_list = os.path.join(SLIDES_DIR, "slides.txt")
    slide_time = round(audio_dur / total, 2)
    nl = chr(10)
    txt_content = []
    for i in range(1, total + 1):
        s_p = os.path.join(SLIDES_DIR, f"slide_{i}.png")
        txt_content.append(f"file '{s_p}'" + nl)
        txt_content.append(f"duration {slide_time}" + nl)
    last_p = os.path.join(SLIDES_DIR, f"slide_{total}.png")
    txt_content.append(f"file '{last_p}'" + nl)
    with open(concat_list, "w", encoding="utf-8") as cl:
        cl.writelines(txt_content)
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", concat_list,
        "-i", audio_path,
        "-map", "0:v:0", "-map", "1:a:0",
        "-vf", "fps=25,format=yuv420p",
        "-c:v", "libx264", "-preset", "ultrafast",
        "-threads", "1",
        "-c:a", "aac", "-b:a", "96k",
        "-shortest",
        video_path
    ]
    subprocess.run(cmd, check=True)

    if os.path.exists(concat_list):
        os.remove(concat_list)

    for f in os.listdir(SLIDES_DIR):
        if f.endswith(".png"):
            try: os.remove(os.path.join(SLIDES_DIR, f))
            except: pass

    return video_path, matrix

if __name__ == "__main__":
    import json
    if len(sys.argv) > 1:
        target_name = sys.argv[1]
        v_path, mat = generate_video_for_name(target_name)
        if v_path and mat:
            print("RESULT_JSON:" + json.dumps({"video": v_path, "matrix": mat}, ensure_ascii=False))
