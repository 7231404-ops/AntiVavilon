#!/usr/bin/env python3
import os
import sys
import subprocess
import requests

PROMO_VIDEO = os.path.expanduser("~/AntiVavilon/output/radio102_announcer_promo.mp4")
REPORT_SCRIPT = os.path.expanduser("~/AntiVavilon/morning_report.sh")

def get_report_text():
    try:
        res = subprocess.run(["bash", REPORT_SCRIPT], capture_output=True, text=True, check=True)
        return res.stdout.strip()
    except Exception as e:
        return f"⚡ ДОКЛАД УЗЛА TCH-20\nОшибка сбора отчёта: {e}"

def main():
    if not os.path.exists(PROMO_VIDEO):
        print(f"[-] Видеофайл не найден: {PROMO_VIDEO}")
        sys.exit(1)

    token = sys.argv[1].strip() if len(sys.argv) > 1 else input("Введите BOT_TOKEN: ").strip()
    chat_id = sys.argv[2].strip() if len(sys.argv) > 2 else input("Введите CHAT_ID: ").strip()

    report_text = get_report_text()

    caption = (
        f"{report_text}\n\n"
        "📻 Видеоряд: Осциллограф 432 Гц (3:2)\n"
        "🎙 Озвучка: espeak + мастер-компрессор\n"
        "#радио102 #ревизия #shorts"
    )

    if len(caption) > 1024:
        caption = caption[:1020] + "..."

    url = f"https://api.telegram.org/bot{token}/sendVideo"
    print(f"[+] Передача промо-видео ({os.path.getsize(PROMO_VIDEO) / 1024:.1f} KB) с отчётом...")

    with open(PROMO_VIDEO, "rb") as video:
        files = {"video": video}
        data = {
            "chat_id": chat_id,
            "caption": caption,
            "supports_streaming": True
        }
        res = requests.post(url, data=data, files=files, timeout=120)

    if res.status_code == 200:
        print("[УСПЕШНО] Пакет (видео + утренний отчёт) доставлен в Telegram.")
    else:
        print(f"[-] Ошибка отправки [{res.status_code}]: {res.text}")

if __name__ == "__main__":
    main()
