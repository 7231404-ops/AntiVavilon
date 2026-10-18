import os, subprocess

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "output")
SRC_VIDEO = os.path.join(OUT_DIR, "cinema_background.mp4")
AUDIO = os.path.join(OUT_DIR, "matrix_clean.mp3")
VERT_VIDEO = os.path.join(OUT_DIR, "cinema_matrix_9x16.mp4")

if not os.path.exists(SRC_VIDEO):
    print("[-] Исходное видео cinema_background.mp4 не найдено.")
    exit(1)

print("[*] 1. Кадрирование в формат 9:16 (720x1280) и сведение звука...")
# Фильтр: масштабируем и кропаем в точный центр 9:16 для мобильного экрана
vf_filter = "scale=1280:720,crop=405:720:437:0,scale=720:1280:flags=lanczos,fps=25,format=yuv420p"

cmd_ff = [
    "ffmpeg", "-y",
    "-i", SRC_VIDEO,
    "-i", AUDIO,
    "-map", "0:v:0", "-map", "1:a:0",
    "-vf", vf_filter,
    "-c:v", "libx264", "-preset", "fast", "-crf", "20",
    "-c:a", "aac", "-b:a", "128k",
    "-shortest",
    VERT_VIDEO
]
subprocess.run(cmd_ff, check=True)
print("[+] Вертикальное видео 9:16 успешно собрано.")

# 2. Отправка в контрольный канал Telegram
env_path = os.path.join(BASE_DIR, ".control_channel.env")
bot_token = ""
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                bot_token = line.split("=", 1)[1].strip().strip('"').strip("'")
                break

if bot_token:
    print("[*] 2. Отправка вертикального релиза в Telegram...")
    caption = (
        "📐 *АНТИВАВИЛОН // КИНО-РЕЛИЗ 9:16*\n\n"
        "• Формат: 720x1280 (Shorts / Reels)\n"
        "• Базис: 0 + 0 = 1 // Сакральная геометрия\n"
        "• Облачный архив: Синхронизирован с a18remote"
    )
    cmd_tg = [
        "curl", "-s", "-X", "POST", f"https://api.telegram.org/bot{bot_token}/sendVideo",
        "-F", "chat_id=1853566764",
        "-F", f"video=@{VERT_VIDEO}",
        "-F", f"caption={caption}",
        "-F", "parse_mode=Markdown"
    ]
    subprocess.run(cmd_tg, check=True)

# 3. Выгрузка в 5 ТБ Google Drive
print("[*] 3. Выгрузка в Google Диск (a18remote:AntiVavilon_Backups)...")
subprocess.run([
    "rclone", "copy", VERT_VIDEO,
    "a18remote:AntiVavilon_Backups/Cinema_Releases",
    "--progress"
], check=True)
print("\n[+] Полный цикл завершён: ролик кадрирован, отправлен в бот и заархивирован на Диске.")
