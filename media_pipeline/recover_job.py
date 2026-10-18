import os, json, subprocess, urllib.request

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "output")
env_path = os.path.join(BASE_DIR, ".control_channel.env")

rep_token, bot_token = "", ""
with open(env_path, "r", encoding="utf-8") as f:
    for line in f:
        if line.startswith("REPLICATE_API_TOKEN="):
            rep_token = line.split("=", 1)[1].strip().strip('"').strip("'")
        elif line.startswith("TELEGRAM_BOT_TOKEN="):
            bot_token = line.split("=", 1)[1].strip().strip('"').strip("'")

pred_id = "fhj7k1y0bnrmt0d15jd84kfbr8"
poll_url = f"https://api.replicate.com/v1/predictions/{pred_id}"
req = urllib.request.Request(poll_url, headers={"Authorization": f"Bearer {rep_token}"})

with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode("utf-8"))

status = data.get("status")
print(f"[*] Статус облачной задачи: {status}")

if status == "succeeded":
    video_url = data.get("output")
    raw_file = os.path.join(OUT_DIR, "latest_raw.mp4")
    final_file = os.path.join(OUT_DIR, "latest_release_9x16.mp4")
    
    print("[*] Загрузка готового видеоряда...")
    urllib.request.urlretrieve(video_url, raw_file)
    
    print("[*] Локальная сборка 9:16 + плашка 0+0=1 + звук...")
    audio_path = os.path.join(OUT_DIR, "matrix_clean.mp3")
    filters = (
        "scale=1280:720,"
        "crop=405:720:437:0,"
        "scale=720:1280:flags=lanczos,"
        "drawtext=text='0 + 0 = 1 // АНТИВАВИЛОН':fontcolor=white:fontsize=32:x=(w-text_w)/2:y=h-120:box=1:boxcolor=black@0.5:boxborderw=10,"
        "fps=25,format=yuv420p"
    )
    
    ff_cmd = [
        "ffmpeg", "-y", "-i", raw_file,
        "-i", audio_path, "-map", "0:v:0", "-map", "1:a:0",
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        "-vf", filters, "-c:v", "libx264", "-preset", "fast", "-crf", "20",
        final_file
    ]
    subprocess.run(ff_cmd, check=True)
    
    print("[*] Отправка видео и текста в Telegram...")
    caption = (
        "⚡ <b>АНТИВАВИЛОН // ГЛАГОЛЬ (УСТОЙ)</b>\n\n"
        "• <b>Счёт</b>: Четыре (Устой)\n"
        "• <b>Суть</b>: Материализация через вибрацию и действие. Выход из иллюзии системы.\n"
        "• <b>Формула</b>: 0 + 0 = 1\n\n"
        "💎 <b>Монетизация и доступ</b>: Активируй свой суверенный источник дохода.\n"
        "📩 Связь: <a href=\"https://t.me/Davydov_SP\">@Davydov_SP</a>"
    )
    subprocess.run([
        "curl", "-s", "-X", "POST", f"https://api.telegram.org/bot{bot_token}/sendVideo",
        "-F", "chat_id=1853566764",
        "-F", f"video=@{final_file}",
        "-F", f"caption={caption}",
        "-F", "parse_mode=HTML"
    ], check=True)
    
    print("[*] Синхронизация с Google Диском...")
    subprocess.run([
        "rclone", "copy", final_file,
        "a18remote:AntiVavilon_Backups/Cinema_Releases",
        "--progress"
    ], check=True)
    print("\n[+] Узел Глаголь успешно закрыт и заархивирован!")
else:
    print(f"[-] Задача завершилась со статусом: {status}")
