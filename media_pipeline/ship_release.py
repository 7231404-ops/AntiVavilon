import os, subprocess, requests

BASE_DIR = os.path.expanduser("~/AntiVavilon")
final_file = os.path.join(BASE_DIR, "output/latest_release_9x16.mp4")

# Чтение токена
bot_token = ""
with open(os.path.join(BASE_DIR, ".control_channel.env")) as f:
    for line in f:
        if line.startswith("TELEGRAM_BOT_TOKEN="):
            bot_token = line.split("=", 1)[1].strip().strip('"').strip("'")

caption = (
    "⚡ <b>АНТИВАВИЛОН // ГЛАГОЛЬ (УСТОЙ)</b>\n\n"
    "• <b>Концепт</b>: ГЛАГОЛЬ // Четыре (Устой)\n"
    "• <b>Алгоритм</b>: 0 + 0 = 1\n"
    "• <b>Синтез</b>: Процедурный фрактал (Zero-Cost)\n\n"
    "💎 <b>Монетизация</b>: <a href=\"https://t.me/Davydov_SP\">@Davydov_SP</a>"
)

print("[*] Потоковая отправка в Telegram...")
url = f"https://api.telegram.org/bot{bot_token}/sendVideo"
with open(final_file, "rb") as video:
    r = requests.post(
        url,
        data={"chat_id": "1853566764", "caption": caption, "parse_mode": "HTML"},
        files={"video": video},
        timeout=60
    )
    print(f"[+] Telegram: {r.status_code}")

print("[*] Выгрузка на Google Диск...")
subprocess.run([
    "rclone", "copy", final_file,
    "a18remote:AntiVavilon_Backups/Cinema_Releases",
    "--progress"
], check=True)
print("[+] Готово!")
