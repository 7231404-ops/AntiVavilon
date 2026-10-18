#!/usr/bin/env python3
import os
import sys
import requests

VIDEO_PATH = os.path.expanduser("~/AntiVavilon/output/radio102_announcer_promo.mp4")

def main():
    if not os.path.exists(VIDEO_PATH):
        print(f"[-] Видео не найдено по пути: {VIDEO_PATH}")
        sys.exit(1)

    if len(sys.argv) >= 3:
        token = sys.argv[1].strip()
        chat_id = sys.argv[2].strip()
    else:
        token = input("Введите BOT_TOKEN: ").strip()
        chat_id = input("Введите CHAT_ID: ").strip()

    if not token or not chat_id:
        print("[-] Токен и ID чата обязательны для заполнения.")
        sys.exit(1)

    url = f"https://api.telegram.org/bot{token}/sendVideo"
    caption = (
        "📻 РАДИО-102 | ЭФИРНЫЙ МОДУЛЬ 432 ГЦ\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "• Диктор: espeak / FM-компрессия\n"
        "• Трёхголосный пэд 432 Гц (Ля + Ми + До#)\n"
        "• Осциллограф Лиссажу (резонанс 3:2)\n"
        "• Контур: AntiVavilon / Citadel A18 (100% On-Premise)\n\n"
        "#радио102 #гармоника432 #осциллограф #shorts"
    )

    print(f"[+] Отправка видео ({os.path.getsize(VIDEO_PATH) / 1024:.1f} KB) в Telegram...")
    
    with open(VIDEO_PATH, "rb") as f:
        files = {"video": f}
        data = {"chat_id": chat_id, "caption": caption, "supports_streaming": True}
        response = requests.post(url, data=data, files=files, timeout=90)

    if response.status_code == 200:
        print("[УСПЕШНО] Видео доставлено в канал/чат.")
    else:
        print(f"[-] Ошибка отправки [{response.status_code}]: {response.text}")

if __name__ == "__main__":
    main()
