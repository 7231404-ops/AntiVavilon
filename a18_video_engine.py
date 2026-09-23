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
TMP_FRAMES = os.path.join(BASE_DIR, "media/render_frames")
OUT_DIR = os.path.join(BASE_DIR, "modules/radio102/videos_real")
os.makedirs(TMP_FRAMES, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

class A18VideoEngine:
    def __init__(self, fps=30, duration_sec=12):
        self.fps = fps
        self.total_frames = fps * duration_sec

    def ease_out_bounce(self, x):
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

    def ease_out_cubic(self, x):
        return 1 - math.pow(1 - x, 3)

    def render_svg_frame(self, frame_idx, data):
        t = frame_idx / self.fps

        op_cmd = min(1.0, max(0.0, (t - 0.5) / 0.5))
        y_cmd = 350 - int(self.ease_out_cubic(op_cmd) * 30)

        op_inv = min(1.0, max(0.0, (t - 2.0) / 0.6))
        y_inv = 500 - int(self.ease_out_cubic(op_inv) * 40)

        if t < 5.0:
            push_y = -220
            push_op = 0.0
        elif t <= 6.2:
            progress = (t - 5.0) / 1.2
            bounce = self.ease_out_bounce(progress)
            push_y = -220 + int(bounce * 340)
            push_op = min(1.0, progress * 2)
        else:
            push_y = 120
            push_op = 1.0

        op_paid = min(1.0, max(0.0, (t - 6.5) / 0.5))
        y_paid = 870 - int(self.ease_out_cubic(op_paid) * 40)

        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
          <defs>
            <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="#0b0f19"/><stop offset="100%" stop-color="#050811"/>
            </linearGradient>
            <filter id="shadow"><feDropShadow dx="0" dy="25" stdDeviation="35" flood-color="#000" flood-opacity="0.8"/></filter>
            <filter id="glass"><feDropShadow dx="0" dy="18" stdDeviation="25" flood-color="#000" flood-opacity="0.45"/></filter>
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

            <g transform="translate(35, {push_y})" opacity="{push_op}" filter="url(#glass)">
              <rect width="750" height="170" rx="42" fill="#ffffff" fill-opacity="0.96"/>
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
        return svg

    async def generate_audio(self, voice_text, audio_path):
        comm = edge_tts.Communicate(voice_text, "ru-RU-DmitryNeural", rate="+12%")
        await comm.save(audio_path)

    def build_video(self, data, voice_text, output_file):
        audio_path = os.path.join(TMP_FRAMES, "engine_voice.mp3")
        print("🎙 Синтез озвучки...")
        asyncio.run(self.generate_audio(voice_text, audio_path))

        print(f"🎬 Рендер {self.total_frames} кадров анимации (30 FPS)...")
        for f in os.listdir(TMP_FRAMES):
            if f.endswith(".png") or f.endswith(".svg"):
                os.remove(os.path.join(TMP_FRAMES, f))

        for idx in range(self.total_frames):
            svg_content = self.render_svg_frame(idx, data)
            svg_file = os.path.join(TMP_FRAMES, f"f_{idx:04d}.svg")
            png_file = os.path.join(TMP_FRAMES, f"f_{idx:04d}.png")
            with open(svg_file, "w", encoding="utf-8") as f:
                f.write(svg_content)
            subprocess.run(["rsvg-convert", "-w", "1080", "-h", "1920", svg_file, "-o", png_file], check=True)
            os.remove(svg_file)

        print("⚡️ Сборка MP4 потока через FFmpeg...")
        cmd = [
            "ffmpeg", "-y",
            "-framerate", str(self.fps),
            "-i", os.path.join(TMP_FRAMES, "f_%04d.png"),
            "-i", audio_path,
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            output_file
        ]
        subprocess.run(cmd, check=True)
        print(f"✅ Финальное видео собрано: {output_file}")

        for f in os.listdir(TMP_FRAMES):
            if f.endswith(".png"):
                os.remove(os.path.join(TMP_FRAMES, f))

if __name__ == "__main__":
    engine = A18VideoEngine(fps=30, duration_sec=12)
    demo_data = {
        "client": "ТОО «Вектор-Агро»",
        "amount": "15 000",
        "inv_id": "5510"
    }
    voice = "Смотрите, как работает автоматизация Kaspi. Вводим команду, бот выставляет счет, клиент платит, а система сама ловит оплату и отдает акт. Внедрение под ключ — пятнадцать тысяч тенге."
    out_mp4 = os.path.join(OUT_DIR, "a18_perfect_demo.mp4")
    
    engine.build_video(demo_data, voice, out_mp4)

    if BOT_TOKEN and ADMIN_ID:
        print("📤 Отправка в Telegram...")
        url = f"https://api.telegram.org/bot{BOT_TOKEN.strip()}/sendVideo"
        with open(out_mp4, "rb") as vf:
            requests.post(url, files={"video": vf}, data={
                "chat_id": str(ADMIN_ID).strip(),
                "caption": "🎬 **АВТОНОМНЫЙ РЕНДЕР ДВИЖКА A18 (1080x1920)**\n\n✨ Плавная физика Bounce для Kaspi Push\n✨ Пошаговое появление сообщений\n✨ Чистый звук и типографика",
                "parse_mode": "Markdown",
                "supports_streaming": True
            }, timeout=180)
        print("🚀 Доставлено!")
