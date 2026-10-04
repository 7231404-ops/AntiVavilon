#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import subprocess
import os
import sys
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
DATA_DIR = BASE / "data"
LOG_DIR = BASE / "logs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

POSTER_SVG = DATA_DIR / "slavic_math_poster.svg"
POSTER_PNG = DATA_DIR / "slavic_math_poster.png"
OUT_VIDEO = DATA_DIR / "slavic_math_shorts.mp4"

# 1. Поиск рабочего токена и чата
token = ""
chat_id = "1853566764"

for env_path in [BASE / ".control_channel.env", Path.home() / ".control_channel.env"]:
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                val = line.split("=", 1)[1].strip().strip('"').strip("'")
                if len(val) > 20 and not val.startswith("ВАШ_"):
                    token = val
            if line.startswith("TELEGRAM_CHAT_ID=") or line.startswith("ADMIN_CHAT_ID="):
                chat_id = line.split("=", 1)[1].strip().strip('"').strip("'")

if not token:
    print("[!] Токен не найден в .control_channel.env")
    sys.exit(1)

# 2. Формирование векторного плаката
svg_content = """<svg xmlns="http://www.w3.org/2000/svg" width="720" height="1280" viewBox="0 0 720 1280">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09090b"/>
      <stop offset="50%" stop-color="#18181b"/>
      <stop offset="100%" stop-color="#0a0a0c"/>
    </linearGradient>
  </defs>
  <rect width="720" height="1280" fill="url(#bg)"/>
  <rect x="25" y="25" width="670" height="1230" fill="none" stroke="#eab308" stroke-width="3" rx="16"/>

  <text x="360" y="160" text-anchor="middle" fill="#eab308" font-size="34" font-weight="bold" font-family="monospace">СЛАВЯНСКАЯ АРИФМЕТИКА</text>
  <text x="360" y="210" text-anchor="middle" fill="#a1a1aa" font-size="20" font-family="monospace">АКСИОМА СУВЕРЕНИТЕТА</text>
  <line x1="80" y1="240" x2="640" y2="240" stroke="#3f3f46" stroke-width="2"/>

  <rect x="80" y="280" width="560" height="160" fill="#1c1917" rx="12" stroke="#eab308" stroke-width="2"/>
  <text x="360" y="370" text-anchor="middle" fill="#facc15" font-size="76" font-weight="bold" font-family="monospace">0 + 0 = 1</text>
  <text x="360" y="415" text-anchor="middle" fill="#38bdf8" font-size="19" font-family="monospace">ВОЛЯ + ДЕЙСТВИЕ = МАТЕРИАЛИЗАЦИЯ</text>

  <text x="360" y="510" text-anchor="middle" fill="#eab308" font-size="24" font-weight="bold" font-family="monospace">МАТРИЦА БУКВИЦЫ И ЦИФИРЬ</text>
  <rect x="80" y="535" width="560" height="120" fill="#27272a" rx="10" stroke="#52525b"/>
  <text x="360" y="585" text-anchor="middle" fill="#ffffff" font-size="22" font-family="monospace">Иже(8) + Вѣди(2) + Азъ(1) + Нашь(50)</text>
  <text x="360" y="625" text-anchor="middle" fill="#4ade80" font-size="22" font-weight="bold" font-family="monospace">КОРЕНЬ = 7 | ВЕКТОР = 61 МЕРА</text>

  <rect x="80" y="685" width="560" height="130" fill="#18181b" rx="10" stroke="#eab308" stroke-width="1"/>
  <text x="360" y="730" text-anchor="middle" fill="#a1a1aa" font-size="18" font-family="monospace">СЛАВЯНСКАЯ МЕРНАЯ СИСТЕМА</text>
  <text x="360" y="770" text-anchor="middle" fill="#facc15" font-size="26" font-weight="bold" font-family="monospace">1 СОРОКОВНИК + 21 МЕРА</text>
  <text x="360" y="800" text-anchor="middle" fill="#71717a" font-size="16" font-family="monospace">Счет без паразитарных дробей Вавилона</text>

  <rect x="80" y="845" width="560" height="140" fill="#14532d" rx="12" stroke="#22c55e" stroke-width="2"/>
  <text x="360" y="890" text-anchor="middle" fill="#ffffff" font-size="20" font-family="monospace">ЭМИССИЯ СУВЕРЕННОГО ПАСПОРТА</text>
  <text x="360" y="935" text-anchor="middle" fill="#4ade80" font-size="36" font-weight="bold" font-family="monospace">5 000 KZT</text>
  <text x="360" y="965" text-anchor="middle" fill="#bbf7d0" font-size="15" font-family="monospace">ВЕРИФИКАЦИЯ QR // SHA-256 ПЛОМБА</text>

  <line x1="80" y1="1025" x2="640" y2="1025" stroke="#3f3f46" stroke-width="1"/>
  <text x="360" y="1070" text-anchor="middle" fill="#eab308" font-size="20" font-weight="bold" font-family="monospace">РАДИО-102 // ЧИСТЫЙ СТРОЙ 432 Гц</text>
  <text x="360" y="1105" text-anchor="middle" fill="#a1a1aa" font-size="16" font-family="monospace">Узел TCH-20 | Костанай | ст. 395 ГК РК</text>
  <text x="360" y="1140" text-anchor="middle" fill="#38bdf8" font-size="17" font-family="monospace">@A18_SYSTEMS_bot</text>
</svg>"""

POSTER_SVG.write_text(svg_content, encoding="utf-8")

# 3. Рендер SVG в PNG и сборка 10-секундного MP4 со строем 432 Гц
subprocess.run(["rsvg-convert", "-w", "720", "-h", "1280", str(POSTER_SVG), "-o", str(POSTER_PNG)], check=True)

ffmpeg_cmd = [
    "ffmpeg", "-y",
    "-loop", "1", "-framerate", "30", "-t", "10",
    "-i", str(POSTER_PNG),
    "-f", "lavfi", "-t", "10",
    "-i", "sine=frequency=432:sample_rate=44100",
    "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "128k",
    "-shortest",
    str(OUT_VIDEO)
]
subprocess.run(ffmpeg_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)

# 4. Отправка в Telegram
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
    "-F", f"video=@{OUT_VIDEO}",
    "-F", f"caption={caption}",
    "-F", "parse_mode=HTML"
]
subprocess.run(curl_cmd, capture_output=True, text=True)
print("[+] Видео Shorts сгенерировано и выгружено.")
