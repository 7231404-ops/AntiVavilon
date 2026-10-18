import os, subprocess

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "output")
VERT_VIDEO = os.path.join(OUT_DIR, "cinema_matrix_9x16.mp4")
BRANDED_VIDEO = os.path.join(OUT_DIR, "cinema_matrix_branded.mp4")

if not os.path.exists(VERT_VIDEO):
    print("[-] Ошибка: базовый вертикальный файл не найден.")
    exit(1)

print("[*] Наложение матричного слоя 0+0=1 через ffmpeg...")

# Фильтр наложения текста: полупрозрачная плашка с формулой внизу кадра
# Используем стандартные шрифты Termux, либо рисуем текстовый вектор
drawtext_filter = (
    "drawtext=text='0 + 0 = 1 // АНТИВАВИЛОН':"
    "fontcolor=white:fontsize=32:x=(w-text_w)/2:y=h-120:"
    "box=1:boxcolor=black@0.5:boxborderw=10"
)

cmd_brand = [
    "ffmpeg", "-y",
    "-i", VERT_VIDEO,
    "-vf", drawtext_filter,
    "-c:v", "libx264", "-preset", "fast", "-crf", "20",
    "-c:a", "copy",
    BRANDED_VIDEO
]
subprocess.run(cmd_brand, check=True)
print("[+] Брендирование видео завершено.")

# Чтение токена Telegram
env_path = os.path.join(BASE_DIR, ".control_channel.env")
bot_token = ""
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                bot_token = line.split("=", 1)[1].strip().strip('"').strip("'")
                break

if bot_token:
    print("[*] Отправка брендированного релиза в Telegram...")
    caption = (
        "⚡ *АНТИВАВИЛОН // МАТРИЧНЫЙ РЕЛИЗ*\n\n"
        "• Алгоритм: 0 + 0 = 1\n"
        "• Слой: Интегрирована сакральная семантика\n"
        "• Статус: Готово к дистрибуции"
    )
    subprocess.run([
        "curl", "-s", "-X", "POST", f"https://api.telegram.org/bot{bot_token}/sendVideo",
        "-F", "chat_id=1853566764",
        "-F", f"video=@{BRANDED_VIDEO}",
        "-F", f"caption={caption}",
        "-F", "parse_mode=Markdown"
    ], check=True)

print("[*] Синхронизация с 5 ТБ Google Диском (a18remote)...")
subprocess.run([
    "rclone", "copy", BRANDED_VIDEO,
    "a18remote:AntiVavilon_Backups/Cinema_Releases",
    "--progress"
], check=True)

print("\n[+] Полный цикл с брендингом успешно завершён!")
