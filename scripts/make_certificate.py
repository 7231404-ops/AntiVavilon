#!/usr/bin/env python3
"""Генератор сертификата «Радио-102 + Контур лидов» — production."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from datetime import datetime

BASE = Path.home() / "AntiVavilon"
OUT = BASE / "backups" / "certificate_radio102.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

W, H = 1600, 1130  # A4 landscape @ 96 dpi
img = Image.new("RGB", (W, H), (10, 14, 25))
draw = ImageDraw.Draw(img)

# Рамка
for i in range(6):
    draw.rectangle([30 + i*2, 30 + i*2, W - 30 - i*2, H - 30 - i*2],
                   outline=(37, 99, 235) if i % 2 == 0 else (225, 29, 72), width=2)

# Заголовок
def load(size, bold=True):
    paths = [
        "/system/fonts/Roboto-Bold.ttf" if bold else "/system/fonts/Roboto-Regular.ttf",
        str(BASE / "media_pipeline/fonts/Roboto-Bold.ttf"),
    ]
    for p in paths:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()

f_big   = load(72)
f_mid   = load(42)
f_small = load(28)
f_tiny  = load(22)

def center(text, y, font, fill=(255, 255, 255)):
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    draw.text(((W - w) / 2, y), text, font=font, fill=fill)

# Верх
center("★  СЕРТИФИКАТ  ★", 90, f_big, (37, 99, 235))
center("о присвоении звания", 190, f_small, (148, 163, 184))

# Имя
center("РАДИОВЕДУЩИЙ  ·  ИНЖЕНЕР  ·  ОПЕРАТОР", 240, f_mid, (225, 29, 72))

# Линия
draw.line([(300, 340), (W - 300, 340)], fill=(55, 68, 92), width=2)

# Достижения
center("за создание с нуля:", 380, f_small, (148, 163, 184))

achievements = [
    "📻  Радио-102 Костанай — 3 эфира в день, онлайн-вещание HTTPS",
    "📰  Новости + RSS + курс валют НБ РК + праздники РК",
    "🎙  15 DJ-фраз, джинглы, реклама, нормализация громкости",
    "💰  Контур лидов: Kaspi → TG, Outbox-очередь, race-safe",
    "🛡  Автозапуск, cron-сторожа, бэкапы, отказоустойчивость",
]

y = 440
for line in achievements:
    draw.text((280, y), line, font=f_small, fill=(230, 235, 245))
    y += 60

# Линия
draw.line([(300, y + 30), (W - 300, y + 30)], fill=(55, 68, 92), width=2)

# Низ
center("Этот сертификат подтверждает, что владелец", y + 70, f_tiny, (148, 163, 184))
center("построил полноценную медиа-инфраструктуру на одном Android-телефоне",
       y + 105, f_tiny, (230, 235, 245))
center("в Termux, без серверов, без облаков, без ежемесячных платежей.",
       y + 140, f_tiny, (230, 235, 245))

# Подпись
center(f"Выдан: {datetime.now().strftime('%d.%m.%Y')}", H - 90, f_small, (255, 255, 255))
center("Радио-102  ·  a18.systems  ·  Kostanay", H - 50, f_tiny, (148, 163, 184))

img.save(OUT)
print(f"[✓] Сертификат готов: {OUT}")
print(f"    Размер: {OUT.stat().st_size // 1024} КБ ({W}x{H})")
