import sys
import os
from pathlib import Path
import requests

def send_video_to_channel(file_path: Path, caption: str):
    bot_token = os.getenv("TG_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TG_CHAT_ID", "").strip()

    if not bot_token or not chat_id:
        print("[!] Ошибка: TG_BOT_TOKEN или TG_CHAT_ID не заданы в окружении.")
        print("    Задайте их командой:")
        print("    export TG_BOT_TOKEN='ваш_полный_токен'")
        print("    export TG_CHAT_ID='ваш_chat_id'")
        sys.exit(1)

    if not file_path.exists():
        print(f"[!] Файл не найден: {file_path}")
        sys.exit(1)

    url = f"https://api.telegram.org/bot{bot_token}/sendVideo"
    print(f"[*] Отправка {file_path.name} в чат {chat_id}...")

    with open(file_path, "rb") as video_file:
        payload = {
            "chat_id": chat_id,
            "caption": caption,
            "supports_streaming": True
        }
        files = {
            "video": (file_path.name, video_file, "video/mp4")
        }
        try:
            res = requests.post(url, data=payload, files=files, timeout=120)
            if res.status_code == 200:
                print(f"[✓] Видео успешно доставлено в Telegram!")
                return True
            else:
                print(f"[!] Сбой Telegram API ({res.status_code}):\n{res.text}")
                return False
        except Exception as e:
            print(f"[!] Сетевой сбой при передаче: {e}")
            return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 tg_publisher.py <путь_к_mp4> [подпись]")
        sys.exit(1)

    target = Path(sys.argv[1])
    text = sys.argv[2] if len(sys.argv) > 2 else "Радио-102 | Волна 432 Гц | АнтиВавилон"
    send_video_to_channel(target, text)
