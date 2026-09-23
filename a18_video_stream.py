import os
import math
import asyncio
import subprocess
import requests
import edge_tts
from dotenv import load_dotenv

load_dotenv(os.path.expanduser("~/AntiVavilon/.env"))
BOT_TOKEN = os.getenv("BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
ADMIN_ID = os.getenv("ADMIN_ID") or os.getenv("ADMIN_CHAT_ID")

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "modules/radio102/videos_real")
os.makedirs(OUT_DIR, exist_ok=True)

FPS = 25
DURATION = 10
TOTAL_FRAMES = FPS * DURATION
OUT_MP4 = os.path.join(OUT_DIR, "a18_stream_demo.mp4")
AUDIO_PATH = os.path.join(BASE_DIR, "media/voice_temp.mp3")

def ease_out_bounce(x):
    n1, d1 = 7.5625, 2.75
    if x < 1 / d1: return n1 * x * x
    elif x < 2 / d1:
        x -= 1.5 / d1
        return n1 * x * x + 0.75
    elif x < 2.5 / d1:
        x -= 2.25 / d1
        return n1 * x * x + 0.9375
    else:
        x -= 2.625 / d1
        return n1 * x * x + 0.984375

def ease_out_cubic(x):
    return 1 - math.pow(1 - x, 3)

def get_svg(t, data):
    op_cmd = min(1.0, max(0.0, (t - 0.3) / 0.4))
    y_cmd = 350 - int(ease_out_cubic(op_cmd) * 30)

    op_inv = min(1.0, max(0.0, (t - 1.5) / 0.5))
    y_inv = 500 - int(ease_out_cubic(op_inv) * 40)

    if t < 4.0:
        push_y, push_op = -220, 0.0
    elif t <= 5.0:
        prog = (t - 4.0) / 1.0
        push_y = -220 + int(ease_out_bounce(prog) * 340)
        push_op = min(1.0, prog * 2)
    else:
        push_y, push_op = 120, 1.0

    op_paid = min(1.0, max(0.0, (t - 5.2) / 0.4))
    y_paid = 870 - int(ease_out_cubic(op_paid) * 40)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
      <defs>
        <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#0b0f19"/><stop offset="100%" stop-color="#050811"/></linearGradient>
        <filter id="shadow"><feDropShadow dx="0" dy="25" stdDeviation="35" flood-color="#000" flood-opacity="0.8"/></filter>
      </defs>
      <rect width="1080" height="1920" fill="url(#bg)"/>
      <g transform="translate(115, 120)" filter="url(#shadow)">
        <rect width="850" height="1680" rx="90" fill="#1e293b" stroke="#334155" stroke-width="6"/>
        <rect x="15" y="15" width="820" height="1650" rx="76" fill="#17212b"/>
        <rect x="290" y="35" width="240" height="65" rx="32" fill="#000"/>
        <rect x="15" y="15" width="820" height="180" rx="76" fill="#242f3d"/>
        <rect x="15" y="120" width="820" height="80" fill="#242f3d"/>
        <text x="425" y="165" fill="#fff" font-family="-apple-system, Roboto, sans-serif" font-size="34" font-weight="bold" text-anchor="middle">A18 Systems Bot</text>

        <g opacity="{op_cmd}" transform="translate(0, {y_cmd - 320})">
          <rect x="260" y="320" width="535" height="110" rx="30" fill="#2b5278"/>
          <text x="290" y="385" fill="#fff" font-family="-apple-system, Roboto, sans-serif" font-size="28">/invoice {data['client']} {data['amount']}</text>
        </g>

        <g opacity="{op_inv}" transform="translate(0, {y_inv - 460})">
          <rect x="50" y="460" width="620" height="340" rx="30" fill="#182533" stroke="#2b5278" stroke-width="2"/>
          <text x="85" y="525" fill="#64b5f6" font-family="-apple-system, Roboto, sans-serif" font-size="28" font-weight="bold">📄 СЧЕТ НА ОПЛАТУ № {data['inv_id']}</text>
          <text x="85" y="580" fill="#e2e8f0" font-family="-apple-system, Roboto, sans-serif" font-size="26">Клиент: {data['client']}</text>
          <text x="85" y="630" fill="#e2e8f0" font-family="-apple-system, Roboto, sans-serif" font-size="26">Сумма: {data['amount']} ₸</text>
          <text x="85" y="680" fill="#fbbf24" font-family="-apple-system, Roboto, sans-serif" font-size="26">Статус: 🟡 Ожидает оплаты</text>
          <rect x="85" y="710" width="550" height="65" rx="18" fill="#f14636"/>
          <text x="360" y="752" fill="#fff" font-family="-apple-system, Roboto, sans-serif" font-size="26" font-weight="bold" text-anchor="middle">💳 Оплатить {data['amount']} ₸ в Kaspi</text>
        </g>

        <g opacity="{op_paid}" transform="translate(0, {y_paid - 830})">
          <rect x="50" y="830" width="620" height="180" rx="30" fill="#182533" stroke="#22c55e" stroke-width="3"/>
          <text x="85" y="890" fill="#22c55e" font-family="-apple-system, Roboto, sans-serif" font-size="28" font-weight="bold">✅ ОПЛАТА ПОСТУПИЛА ({data['amount']} ₸)</text>
          <text x="85" y="940" fill="#e2e8f0" font-family="-apple-system, Roboto, sans-serif" font-size="24">Акт сформирован и выслан в чат</text>
        </g>

        <g transform="translate(35, {push_y})" opacity="{push_op}">
          <rect width="750" height="170" rx="42" fill="#ffffff"/>
          <rect x="30" y="35" width="100" height="100" rx="24" fill="#f14636"/>
          <text x="80" y="102" fill="#fff" font-family="-apple-system, Roboto, sans-serif" font-size="56" font-weight="900" text-anchor="middle">K</text>
          <text x="155" y="68" fill="#64748b" font-family="-apple-system, Roboto, sans-serif" font-size="22" font-weight="600">KASPI PAY</text>
          <text x="690" y="68" fill="#94a3b8" font-family="-apple-system, Roboto, sans-serif" font-size="22" text-anchor="end">сейчас</text>
          <text x="155" y="108" fill="#0f172a" font-family="-apple-system, Roboto, sans-serif" font-size="30" font-weight="bold">Пополнение: +{data['amount']} ₸</text>
          <text x="155" y="148" fill="#334155" font-family="-apple-system, Roboto, sans-serif" font-size="24">{data['client']}: Оплата счета № {data['inv_id']}</text>
        </g>
        <rect x="285" y="1620" width="250" height="8" rx="4" fill="#64748b"/>
      </g>
    </svg>"""

async def synth_voice():
    text = "Автоматизация Kaspi Pay. Бот выставляет счет, принимает оплату и мгновенно отправляет акт клиенту. Подключение — 15 000 тенге."
    comm = edge_tts.Communicate(text, "ru-RU-DmitryNeural", rate="+15%")
    await comm.save(AUDIO_PATH)

print("🎙 Озвучка...")
asyncio.run(synth_voice())

print(f"🎬 Потоковый рендер 540x960 (легкий вес, без OOM)...")

data = {"client": "ТОО «Вектор»", "amount": "15 000", "inv_id": "5510"}

ffmpeg_cmd = [
    "ffmpeg", "-y",
    "-f", "image2pipe",
    "-vcodec", "png",
    "-r", str(FPS),
    "-i", "-",
    "-i", AUDIO_PATH,
    "-c:v", "libx264",
    "-preset", "ultrafast",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "128k",
    "-shortest",
    OUT_MP4
]

proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)

for idx in range(TOTAL_FRAMES):
    t = idx / FPS
    svg = get_svg(t, data)
    rsvg = subprocess.Popen(["rsvg-convert", "-w", "540", "-h", "960"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    png_bytes, _ = rsvg.communicate(input=svg.encode("utf-8"))
    proc.stdin.write(png_bytes)
    if idx % 25 == 0:
        print(f"Кадр {idx}/{TOTAL_FRAMES}")

proc.stdin.close()
proc.wait()

print(f"✅ Готово: {OUT_MP4}")

if BOT_TOKEN and ADMIN_ID:
    print("📤 Отправка в Telegram...")
    url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
    with open(OUT_MP4, "rb") as vf:
        requests.post(url, files={"video": vf}, data={
            "chat_id": str(ADMIN_ID).strip(),
            "caption": "🎬 **ДЕМО A18 (ПОТОКОВЫЙ РЕНДЕР)**",
            "supports_streaming": True
        }, timeout=180)
    print("🚀 Доставлено!")
