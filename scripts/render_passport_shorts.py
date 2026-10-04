#!/usr/bin/env python3
import sys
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

def generate_clean_shorts(name: str):
    issuer = ArtifactIssuer()
    order = issuer.issue_passport(name, 5000)
    analysis = order["analysis"]
    seal = order["seal"]
    short_seal = seal[:16]

    out_dir = ROOT_DIR / "media" / "shorts"
    out_dir.mkdir(parents=True, exist_ok=True)
    card_img = out_dir / f"card_{name}.png"
    out_video = out_dir / f"passport_{name}.mp4"

    # 1. Рендерим вертикальную карточку 1080x1920
    img = Image.new("RGB", (1080, 1920), color=(11, 14, 20))
    draw = ImageDraw.Draw(img)

    f_title = get_font(44, bold=True)
    f_sub = get_font(32)
    f_name = get_font(96, bold=True)
    f_bukvy = get_font(40)
    f_label = get_font(38)
    f_val = get_font(42, bold=True)
    f_seal_title = get_font(32)
    f_seal = get_font(36, bold=True)
    f_cta_sub = get_font(38)
    f_cta = get_font(52, bold=True)

    # Рамка золотого канона
    draw.rectangle([(40, 40), (1040, 1880)], outline=(212, 175, 55), width=6)
    draw.rectangle([(55, 55), (1025, 1865)], outline=(40, 50, 70), width=2)

    # Шапка
    draw.text((540, 180), "МАТРИЦА ИМЕНИ 0+0=1", fill=(212, 175, 55), font=f_title, anchor="mm")
    draw.text((540, 245), "СЛАВЯНСКИЙ СОРОКОВОЙ СЧЕТ", fill=(140, 155, 180), font=f_sub, anchor="mm")

    # Имя
    draw.text((540, 440), name.upper(), fill=(255, 255, 255), font=f_name, anchor="mm")
    bukvy_txt = analysis.get('bukvy_chain', '')
    draw.text((540, 530), f"Буквица: {bukvy_txt}", fill=(80, 200, 255), font=f_bukvy, anchor="mm")

    # Разделитель
    draw.line([(100, 620), (980, 620)], fill=(212, 175, 55), width=3)

    # Данные матрицы
    y = 740
    step = 130
    draw.text((120, y), "Славянская мера:", fill=(170, 185, 200), font=f_label, anchor="lm")
    draw.text((960, y), str(analysis.get("slavic_measure", "")), fill=(255, 255, 255), font=f_val, anchor="rm")

    draw.text((120, y + step), "Числовой корень (Коло):", fill=(170, 185, 200), font=f_label, anchor="lm")
    draw.text((960, y + step), str(analysis.get("root_value", "")), fill=(212, 175, 55), font=f_val, anchor="rm")

    draw.text((120, y + step * 2), "Канон системы:", fill=(170, 185, 200), font=f_label, anchor="lm")
    draw.text((960, y + step * 2), "ПОДТВЕРЖДЕНО", fill=(60, 220, 120), font=f_val, anchor="rm")

    # Цифровая пломба
    draw.rectangle([(100, 1160), (980, 1340)], fill=(18, 23, 34), outline=(212, 175, 55), width=2)
    draw.text((540, 1215), "ЦИФРОВАЯ ПЛОМБА КАЗНЫ", fill=(140, 155, 180), font=f_seal_title, anchor="mm")
    draw.text((540, 1275), f"SHA-256: {short_seal}...", fill=(255, 215, 0), font=f_seal, anchor="mm")

    # Призыв заказать
    draw.text((540, 1520), "Узнай сакральный код своего имени", fill=(240, 240, 245), font=f_cta_sub, anchor="mm")
    draw.text((540, 1585), "Официальный расчет в Telegram:", fill=(140, 155, 180), font=f_cta_sub, anchor="mm")

    draw.rectangle([(160, 1660), (920, 1770)], fill=(24, 72, 130), outline=(80, 180, 255), width=2)
    draw.text((540, 1715), "@A18_SYSTEMS_bot", fill=(255, 255, 255), font=f_cta, anchor="mm")

    img.save(str(card_img))

    # 2. Рендерим 12-секундный ролик с чистым электронным суб-басовым тоном (без чужого бреда и голосов)
    audio_synth = "sine=f=80:d=12, lowpass=f=200, volume=0.4"
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(card_img),
        "-f", "lavfi", "-i", audio_synth,
        "-c:v", "libx264", "-t", "12", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        str(out_video)
    ]

    print(f"[*] Рендеринг чистового ролика для {name}...")
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print(f"[+] Готово: {out_video}")

if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "Сергей"
    generate_clean_shorts(name)
