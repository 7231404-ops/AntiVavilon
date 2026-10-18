import os, time, json, subprocess, urllib.request

BASE_DIR = os.path.expanduser("~/AntiVavilon")
OUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUT_DIR, exist_ok=True)

env_path = os.path.join(BASE_DIR, ".control_channel.env")
rep_token = ""
bot_token = ""

if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("REPLICATE_API_TOKEN="):
                rep_token = line.split("=", 1)[1].strip().strip('"\x27')
            elif line.startswith("TELEGRAM_BOT_TOKEN="):
                bot_token = line.split("=", 1)[1].strip().strip('"\x27')

if not rep_token:
    print("[-] Ошибка: REPLICATE_API_TOKEN не найден в .control_channel.env")
    exit(1)

prompt = (
    "Cinematic 8k vertical video 9:16, glowing cybernetic and ancient Slavic runes, "
    "sacred geometry matrix 0+0=1 pulsating with energy, deep space, volumetric lighting, "
    "photorealistic, smooth organic motion, dark cosmic background, gold and cyan neon glow"
)

print("[*] Отправка задачи на Replicate (Minimax Video-01)...")
create_url = "https://api.replicate.com/v1/models/minimax/video-01/predictions"
headers = {
    "Authorization": f"Bearer {rep_token}",
    "Content-Type": "application/json"
}
payload = json.dumps({
    "input": {
        "prompt": prompt,
        "prompt_optimizer": True
    }
}).encode("utf-8")

req = urllib.request.Request(create_url, data=payload, headers=headers)
try:
    with urllib.request.urlopen(req) as resp:
        res_data = json.loads(resp.read().decode("utf-8"))
        pred_id = res_data["id"]
        poll_url = res_data["urls"]["get"]
        print(f"[+] Задача создана: ID={pred_id}")
except Exception as e:
    print(f"[-] Сбой запроса API: {e}")
    exit(1)

print("[*] Генерация на сервере (занимает ~2-3 минуты)...")
video_url = None
while True:
    time.sleep(10)
    poll_req = urllib.request.Request(poll_url, headers={"Authorization": f"Bearer {rep_token}"})
    try:
        with urllib.request.urlopen(poll_req) as resp:
            poll_data = json.loads(resp.read().decode("utf-8"))
            status = poll_data.get("status")
            print(f" -> Статус: {status}...")
            if status == "succeeded":
                video_url = poll_data["output"]
                break
            elif status in ["failed", "canceled"]:
                print(f"[-] Ошибка генерации: {poll_data.get('error')}")
                exit(1)
    except Exception as e:
        print(f"[!] Ошибка проверки: {e}")

raw_mp4 = os.path.join(OUT_DIR, "cinema_background.mp4")
final_mp4 = os.path.join(OUT_DIR, "cinema_matrix_final.mp4")
print(f"[+] Скачивание видео с {video_url}...")
urllib.request.urlretrieve(video_url, raw_mp4)

audio_path = os.path.join(OUT_DIR, "matrix_clean.mp3")
print("[*] Финализация видеоряда и звука...")
if os.path.exists(audio_path):
    subprocess.run([
        "ffmpeg", "-y", "-i", raw_mp4, "-i", audio_path,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
        "-shortest", final_mp4
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
else:
    final_mp4 = raw_mp4

if bot_token:
    caption = (
        "🎬 *АНТИВАВИЛОН // КИНЕМАТОГРАФИЧЕСКИЙ РЕЛИЗ*\n\n"
        "• Движок: Replicate (Minimax Video-01)\n"
        "• Базис: Сакральная геометрия и алгоритм 0+0=1\n"
        "• Статус: Визуальный кино-ряд сформирован"
    )
    cmd = [
        "curl", "-s", "-X", "POST", f"https://api.telegram.org/bot{bot_token}/sendVideo",
        "-F", "chat_id=1853566764",
        "-F", f"video=@{final_mp4}",
        "-F", f"caption={caption}",
        "-F", "parse_mode=Markdown"
    ]
    subprocess.run(cmd, check=True)
    print("\n[+] Кино-ролик успешно доставлен в Telegram!")
else:
    print("[!] Telegram бот-токен не найден для отправки.")
