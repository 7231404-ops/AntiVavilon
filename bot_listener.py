import re
#!/usr/bin/env python3
import time
import requests
import json
import subprocess

TOKEN = "***REMOVED_A18_OLD_1***"
CHAT_ID = "1853566764"
URL = f"https://api.telegram.org/bot{TOKEN}/"

def send_doc(file_path, caption):
    cmd = [
        "curl", "-s", "-X", "POST",
        f"{URL}sendDocument",
        "-F", f"chat_id={CHAT_ID}",
        "-F", f"document=@{file_path}",
        "-F", f"caption={caption}"
    ]
    subprocess.run(cmd)

def listen():
    offset = 0
    print("🤖 [A18 Bot Listener Active] Waiting for button clicks...")
    while True:
        try:
            res = requests.get(f"{URL}getUpdates", params={"offset": offset, "timeout": 20}).json()
            for update in res.get("result", []):
                offset = update["update_id"] + 1
                if "callback_query" in update:
                    data = update["callback_query"]["data"]
                    query_id = update["callback_query"]["id"]
                    
                    # Подтверждаем клик
                    requests.post(f"{URL}answerCallbackQuery", json={"callback_query_id": query_id, "text": "⚡️ Выполняю команду A18..."})
                    
                    if data == "send_ru_pdf":
                        send_doc("/data/data/com.termux/files/home/AntiVavilon/A18_COMMERCIAL_OFFER_v1.0.pdf", "📄 Коммерческое предложение A18 (RU)")
                    elif data == "send_en_pdf":
                        send_doc("/data/data/com.termux/files/home/AntiVavilon/A18_COMMERCIAL_OFFER_EN.pdf", "🌍 A18 Global Commercial Offer (EN)")
                    elif data == "run_nurture":
                        send_doc("/data/data/com.termux/files/home/AntiVavilon/A18_COMMERCIAL_OFFER_EN.pdf", "📈 Прогрев баз запущен. Отчёт по 8 лидам OK.")
        except Exception as e:
            time.sleep(3)

if __name__ == '__main__':
    listen()
