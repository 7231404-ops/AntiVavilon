import os, sys, subprocess, requests

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUT_DIR, exist_ok=True)

final_file = os.path.join(OUT_DIR, "latest_release_9x16.mp4")
audio_path = os.path.join(OUT_DIR, "matrix_clean.mp3")

concept_title = sys.argv[1] if len(sys.argv) > 1 else "АЗЪ // Ноль и Одинъ"

print(f"[*] 1. Процедурный синтез сакральной геометрии: {concept_title}...")

title_file = os.path.join(OUT_DIR, "overlay_title.txt")
with open(title_file, "w", encoding="utf-8") as f:
    f.write(concept_title)

# Строгие лимиты битрейта (CRF 24, maxrate 2800k, bufsize 4000k) для веса ~1.8 МБ
vf_filter = (
    "hue=s=1.8:h=2.5*t,"
    "drawtext=text='АНТИВАВИЛОН':fontcolor=gold:fontsize=46:x=(w-text_w)/2:y=130:shadowcolor=black@0.8:shadowx=3:shadowy=3,"
    f"drawtext=textfile='{title_file}':fontcolor=white:fontsize=36:x=(w-text_w)/2:y=210:box=1:boxcolor=black@0.6:boxborderw=10,"
    "drawtext=text='0 + 0 = 1 // САКРАЛЬНАЯ АЛГЕБРА':fontcolor=cyan:fontsize=30:x=(w-text_w)/2:y=h-140:box=1:boxcolor=black@0.6:boxborderw=10,"
    "fps=25,format=yuv420p"
)

ff_cmd = [
    "ffmpeg", "-y",
    "-f", "lavfi", "-i", "mandelbrot=size=720x1280:rate=25:maxiter=100",
    "-i", audio_path,
    "-vf", vf_filter,
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
    "-b:v", "2400k", "-maxrate", "2800k", "-bufsize", "4000k",
    "-c:a", "aac", "-b:a", "128k",
    "-t", "6",
    final_file
]
subprocess.run(ff_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("[+] Локальный мастер-файл 9:16 сжат и готов.")

# Чтение ключа Telegram
env_path = os.path.join(BASE_DIR, ".control_channel.env")
bot_token = ""
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                bot_token = line.split("=", 1)[1].strip().strip('"').strip("'")
                break

if bot_token:
    print("[*] 2. Потоковая доставка в Telegram...")
    caption = (
        f"⚡ <b>АНТИВАВИЛОН // САКРАЛЬНЫЙ УЗЕЛ</b>\n\n"
        f"• <b>Концепт</b>: {concept_title}\n"
        f"• <b>Алгоритм</b>: 0 + 0 = 1\n"
        f"• <b>Синтез</b>: Процедурный фрактал (Zero-Cost)\n\n"
        f"💎 <b>Монетизация</b>: <a href=\"https://t.me/Davydov_SP\">@Davydov_SP</a>"
    )
    url = f"https://api.telegram.org/bot{bot_token}/sendVideo"
    with open(final_file, "rb") as video_stream:
        requests.post(
            url,
            data={"chat_id": "1853566764", "caption": caption, "parse_mode": "HTML"},
            files={"video": video_stream},
            timeout=30
        )
    print("[+] Релиз успешно отправлен в Telegram.")

print("[*] 3. Архивация в Google Диск (минимальный footprint памяти)...")
subprocess.run([
    "rclone", "copy", final_file,
    "a18remote:AntiVavilon_Backups/Cinema_Releases",
    "--buffer-size", "0M",
    "--use-mmap",
    "--progress"
], check=True)

print("\n[+] ПОЛНЫЙ ЦИКЛ ЗАВЕРШЁН.")
