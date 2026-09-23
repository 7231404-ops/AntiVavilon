import os
import sys
import time
import requests

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
API_BASE = f"https://api.telegram.org/bot{BOT_TOKEN}"

VIDEO_PATH = "/sdcard/DCIM/deadend_remix_07_CINEMA_FINAL.mp4"
QR_PATH = "/sdcard/DCIM/qr_hud_clean.png"

CAPTION_TEXT = (
    "🎬 **A18 SOVEREIGN MESH // STATION REMIX 03 (CINEMA CUT)**\n\n"
    "⚙️ Спецификации мастера:\n"
    "• Хронометраж: 30.10s (CFR 24fps)\n"
    "• Звук: 48kHz Stereo // -15 LUFS\n"
    "• Палитра: Teal / Cold Gold (Кинематографический грейд)\n"
    "• Модуль: Контрастный HUD QR (utopia.a18.systems)\n"
    "• Драматургия: Холодный радио-старт (RU ➔ KK)\n\n"
    "#A18Mesh #AIPartner #SovereignRailway #Cyberpunk #Production"
)

def send_message(text):
    url = f"{API_BASE}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}
    res = requests.post(url, json=payload)
    return res.json()

def send_video():
    if not os.path.exists(VIDEO_PATH):
        print(f"[DISPATCHER] Ошибка: Файл {VIDEO_PATH} не найден.")
        return False
        
    print(f"[DISPATCHER] Отправка видео-мастера ({os.path.getsize(VIDEO_PATH)} байт)...")
    url = f"{API_BASE}/sendVideo"
    with open(VIDEO_PATH, "rb") as video_file:
        files = {"video": video_file}
        data = {
            "chat_id": CHAT_ID,
            "caption": CAPTION_TEXT,
            "parse_mode": "Markdown",
            "supports_streaming": True
        }
        res = requests.post(url, data=data, files=files, timeout=300)
    
    resp_data = res.json()
    if resp_data.get("ok"):
        print("[DISPATCHER] Видео успешно доставлено в канал управления.")
        return True
    else:
        print(f"[DISPATCHER] Ошибка отправки: {resp_data}")
        return False

def generate_report():
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    report = (
        f"📊 **A18 SYSTEM AUDIT & DISPATCH REPORT**\n"
        f"⏱ Время: `{ts}`\n"
        f"📍 Узел: `Kostanay Node / AntiVavilon Engine`\n\n"
        f"• Контейнер: `H.264 / AAC 48kHz`\n"
        f"• Интегральная громкость: `-15.0 LUFS`\n"
        f"• Статус Kandinsky Worker: `MOCK / READY`\n"
        f"• Серия: `remix_03 (Станция)` — ГОТОВО К РЕЛИЗУ\n"
        f"• Следующий этап: `remix_04 (Диспетчер)`"
    )
    return send_message(report)

if __name__ == "__main__":
    if not BOT_TOKEN or not CHAT_ID:
        print("[DISPATCHER] ВНИМАНИЕ: Переменные TELEGRAM_BOT_TOKEN или TELEGRAM_CHAT_ID не заданы.")
        print("[DISPATCHER] Пример запуска:\nexport TELEGRAM_BOT_TOKEN='xxx'\nexport TELEGRAM_CHAT_ID='yyy'\npython a18_telegram_dispatcher.py video")
        sys.exit(1)

    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    
    if cmd == "video":
        send_video()
    elif cmd == "report":
        generate_report()
    else:
        print(f"[DISPATCHER] Неизвестная команда: {cmd}. Используйте 'video' или 'report'.")
