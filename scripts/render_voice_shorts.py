#!/usr/bin/env python3
import sys
import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from commercial.slavic_matrix.artifact_issuer import ArtifactIssuer

def get_font(size: int, bold=False):
    font_paths = [
        "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf" if bold else "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/system/fonts/Roboto-Bold.ttf" if bold else "/system/fonts/Roboto-Regular.ttf",
        "/system/fonts/NotoSansCJK-Regular.ttc"
    ]
    for p in font_paths:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()

def generate_voice_shorts(name: str):
    issuer = ArtifactIssuer()
    order = issuer.issue_passport(name, 5000)
    analysis = order["analysis"]
    seal = order["seal"]
    short_seal = seal[:18]

    out_dir = ROOT_DIR / "media" / "shorts"
    out_dir.mkdir(parents=True, exist_ok=True)
    card_img = out_dir / f"card_{name}.png"
    voice_audio = out_dir / f"voice_{name}.mp3"
    out_video = out_dir / f"passport_{name}_voice.mp4"

    # 1. Текст озвучки (бьет прямо в боль, без воды и фальши)
    script_text = (
        "Каждый день вокруг один стресс, давление и муть. Дома, на работе, в учебе. "
        "Поделиться не с кем: друзья либо высмеют, либо у них самих проблем выше крыши, "
        "а слушать чужие советы нет сил. "
        "В итоге носишь все в себе, пока внутри не выгорит. "
        "Тебе нужна своя точка опоры. Закрытый безопасный контур, где никто не осудит и не станет учить жизни. "
        f"Введи имя в систему, получи цифровой паспорт и расчет истинной матрицы имени {name}. "
        "Разберись в себе, пойми свой корень силы и верни контроль над жизнью. "
        "Переходи в Telegram-бота по ссылке в описании."
    )

    print(f"[*] Генерируем живой голос через edge-tts...")
    # Используем нейросетевой голос DmitryNeural
    tts_cmd = [
        "edge-tts",
        "--voice", "ru-RU-DmitryNeural",
        "--text", script_text,
        "--write-media", str(voice_audio)
    ]
    subprocess.run(tts_cmd, check=True)

    # 2. Рендерим вертикальную карточку 1080x1920
    img = Image.new("RGB", (1080, 1920), color=(11, 14, 20))
    draw = ImageDraw.Draw(img)

    f_title = get_font(44, bold=True)
    f_sub = get_font(30)
    f_name = get_font(100, bold=True)
    f_bukvy = get_font(28)
    f_label = get_font(36)
    f_val = get_font(38, bold=True)
    f_seal_title = get_font(32)
    f_seal = get_font(36, bold=True)
    f_cta_sub = get_font(38)
    f_cta = get_font(52, bold=True)

    # Золотые рамки
    draw.rectangle([(40, 40), (1040, 1880)], outline=(212, 175, 55), width=6)
    draw.rectangle([(55, 55), (1025, 1865)], outline=(40, 50, 70), width=2)

    # Шапка
    draw.text((540, 180), "МАТРИЦА ИМЕНИ 0+0=1", fill=(212, 175, 55), font=f_title, anchor="mm")
    draw.text((540, 245), "СЛАВЯНСКИЙ СОРОКОВОЙ СЧЕТ", fill=(140, 155, 180), font=f_sub, anchor="mm")

    # Имя
    draw.text((540, 430), name.upper(), fill=(255, 255, 255), font=f_name, anchor="mm")

    bukvy_txt = analysis.get('bukvy_chain', '')
    if len(bukvy_txt) > 35:
        parts = bukvy_txt.split(" → ")
        mid = len(parts) // 2
        line1 = " → ".join(parts[:mid]) + " →"
        line2 = " → ".join(parts[mid:])
        draw.text((540, 520), line1, fill=(80, 200, 255), font=f_bukvy, anchor="mm")
        draw.text((540, 565), line2, fill=(80, 200, 255), font=f_bukvy, anchor="mm")
    else:
        draw.text((540, 540), bukvy_txt, fill=(80, 200, 255), font=f_bukvy, anchor="mm")

    draw.line([(100, 640), (980, 640)], fill=(212, 175, 55), width=3)

    y = 760
    step = 140
    draw.text((100, y), "Славянская мера:", fill=(170, 185, 200), font=f_label, anchor="lm")
    draw.text((980, y), str(analysis.get("slavic_measure", "")), fill=(255, 255, 255), font=f_val, anchor="rm")

    draw.text((100, y + step), "Числовой корень (Коло):", fill=(170, 185, 200), font=f_label, anchor="lm")
    draw.text((980, y + step), str(analysis.get("root_value", "")), fill=(212, 175, 55), font=f_val, anchor="rm")

    draw.text((100, y + step * 2), "Канон системы:", fill=(170, 185, 200), font=f_label, anchor="lm")
    draw.text((980, y + step * 2), "ПОДТВЕРЖДЕНО", fill=(60, 220, 120), font=f_val, anchor="rm")

    draw.rectangle([(100, 1180), (980, 1360)], fill=(18, 23, 34), outline=(212, 175, 55), width=2)
    draw.text((540, 1235), "ЦИФРОВАЯ ПЛОМБА КАЗНЫ", fill=(140, 155, 180), font=f_seal_title, anchor="mm")
    draw.text((540, 1295), f"SHA-256: {short_seal}...", fill=(255, 215, 0), font=f_seal, anchor="mm")

    draw.text((540, 1520), "Узнай сакральный код своего имени", fill=(240, 240, 245), font=f_cta_sub, anchor="mm")
    draw.text((540, 1585), "Официальный расчет в Telegram:", fill=(140, 155, 180), font=f_cta_sub, anchor="mm")

    draw.rectangle([(160, 1660), (920, 1770)], fill=(24, 72, 130), outline=(80, 180, 255), width=2)
    draw.text((540, 1715), "@A18_SYSTEMS_bot", fill=(255, 255, 255), font=f_cta, anchor="mm")

    img.save(str(card_img))

    # 3. Собираем ролик под точную длительность дикторского голоса
    print(f"[*] Склеиваем видео с голосом диктора...")
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(card_img),
        "-i", str(voice_audio),
        "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        str(out_video)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"[+] Готово! Ролик: {out_video}")
    return out_video

if __name__ == "__main__":
    generate_voice_shorts("Сергей")
