import os, subprocess, requests

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "output")
final_file = os.path.join(OUT_DIR, "radio102_day_432.mp4")
audio_file = os.path.join(OUT_DIR, "promo_432.mp3")

if not os.path.exists(audio_file):
    audio_file = os.path.join(OUT_DIR, "matrix_clean.mp3")

vf_filter = (
    "mandelbrot=size=720x1280:rate=25:maxiter=135,"
    "hue=s=1.7:h=2.4*t,"
    "drawtext=text='РАДИО-102':fontcolor=gold:fontsize=52:x=(w-text_w)/2:y=140:shadowcolor=black@0.8:shadowx=3:shadowy=3,"
    "drawtext=text='ДНЕВНОЙ РЕЗОНАНС 432 ГЦ':fontcolor=white:fontsize=32:x=(w-text_w)/2:y=220:box=1:boxcolor=black@0.6:boxborderw=10,"
    "drawtext=text='0 + 0 = 1 // СУВЕРЕННЫЙ ЭФИР':fontcolor=cyan:fontsize=30:x=(w-text_w)/2:y=h-140:box=1:boxcolor=black@0.6:boxborderw=10,"
    "fps=25,format=yuv420p"
)

ff_cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", vf_filter,
    "-i", audio_file,
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
    "-b:v", "2400k", "-maxrate", "2800k", "-bufsize", "4000k",
    "-c:a", "aac", "-b:a", "128k",
    "-t", "6",
    final_file
]
subprocess.run(ff_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Отправка в контрольный канал Telegram
env_path = os.path.join(BASE_DIR, ".control_channel.env")
bot_token = ""
with open(env_path, "r", encoding="utf-8") as f:
    for line in f:
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            bot_token = line.split("=", 1)[1].strip().strip('"').strip("'")
            break

caption = (
    "📻 <b>РАДИО-102 // ДНЕВНОЙ РЕЗОНАНС 432 ГЦ</b>\n\n"
    "• <b>Фокус</b>: Гармонизация биоритмов и ясность восприятия\n"
    "• <b>Формула</b>: 0 + 0 = 1 (Преодоление шума матрицы)\n"
    "• <b>Статус вещания</b>: Круглосуточный чистый звук 432 Гц\n\n"
    "💎 <b>Подключение к матрице</b>: <a href=\"https://t.me/Davydov_SP\">@Davydov_SP</a>"
)

with open(final_file, "rb") as v:
    requests.post(
        f"https://api.telegram.org/bot{bot_token}/sendVideo",
        data={"chat_id": "1853566764", "caption": caption, "parse_mode": "HTML"},
        files={"video": v},
        timeout=40
    )

subprocess.run([
    "rclone", "copy", final_file,
    "a18remote:AntiVavilon_Backups/Cinema_Releases",
    "--buffer-size", "0M", "--use-mmap"
], check=True)
