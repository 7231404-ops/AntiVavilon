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

pred_id = "w7e4xag9d5rmy0d15c183wfn0w"
poll_url = f"https://api.replicate.com/v1/predictions/{pred_id}"
req = urllib.request.Request(poll_url, headers={"Authorization": f"Bearer {rep_token}"})

with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode("utf-8"))
    status = data.get("status")
    print(f"[*] Статус задачи: {status}")
    if status == "succeeded":
        video_url = data.get("output")
        raw_mp4 = os.path.join(OUT_DIR, "cinema_background.mp4")
        final_mp4 = os.path.join(OUT_DIR, "cinema_matrix_final.mp4")
        print("[+] Скачивание видеоряда с сервера...")
        urllib.request.urlretrieve(video_url, raw_mp4)

        audio_path = os.path.join(OUT_DIR, "matrix_clean.mp3")
        if os.path.exists(audio_path):
            print("[*] Сведение звука матрицы...")
            subprocess.run([
                "ffmpeg", "-y", "-i", raw_mp4, "-i", audio_path,
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
                "-shortest", final_mp4
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            final_mp4 = raw_mp4

        if bot_token:
            print("[*] Отправка в Telegram...")
            caption = (
                "🎬 *АНТИВАВИЛОН // КИНЕМАТОГРАФИЧЕСКИЙ РЕЛИЗ*\n\n"
                "• Движок: Replicate (Minimax Video-01)\n"
                "• Базис: Сакральная геометрия и алгоритм 0+0=1\n"
                "• Статус: Визуальный кино-ряд сформирован"
            )
            subprocess.run([
                "curl", "-s", "-X", "POST", f"https://api.telegram.org/bot{bot_token}/sendVideo",
                "-F", "chat_id=1853566764",
                "-F", f"video=@{final_mp4}",
                "-F", f"caption={caption}",
                "-F", "parse_mode=Markdown"
            ], check=True)
            print("[+] Видео успешно отправлено в канал!")
    else:
        err_msg = data.get('error')
        print(f"[!] Задача в статусе: {status}, ошибка: {err_msg}")
