#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
sys.path.insert(0, str(BASE))

from commercial.gateway.config import CONFIG

token = CONFIG.bot_token.strip()
chat_id = "1853566764"
video_path = BASE / "data" / "slavic_math_shorts.mp4"

if not video_path.exists():
    print(f"[!] Файл {video_path} не найден!")
    sys.exit(1)

print(f"[*] Токен: {token[:10]}... (длина: {len(token)})")
print(f"[*] Отправка {video_path.name} в чат {chat_id}...")

caption = (
    "⚡ <b>СЛАВЯНСКАЯ АРИФМЕТИКА И БУКВИЦА // TCH-20</b>\n"
    "────────────────────────\n"
    "• <b>Аксиома:</b> <code>0 + 0 = 1</code> (Воля + Действие)\n"
    "• <b>Матрица:</b> Иже(8) + Вѣди(2) + Азъ(1) + Нашь(50)\n"
    "• <b>Счёт:</b> 1 сороковник + 21 мера (без паразитарных дробей)\n"
    "• <b>Частота:</b> 432 Гц гармонический строй\n"
    "• <b>Эмиссия:</b> Паспорт A18 | 5 000 KZT\n"
    "────────────────────────\n"
    "📍 <i>Костанай, Казахстан | ст. 395 ГК РК</i>"
)

curl_cmd = [
    "curl", "-s", "-X", "POST",
    f"https://api.telegram.org/bot{token}/sendVideo",
    "-F", f"chat_id={chat_id}",
    "-F", f"video=@{video_path}",
    "-F", f"caption={caption}",
    "-F", "parse_mode=HTML"
]

res = subprocess.run(curl_cmd, capture_output=True, text=True)
print(f"Результат Telegram: {res.stdout}")
