import re
#!/usr/bin/env python3
import requests, time, subprocess, os

TOKEN = "***REMOVED_A18_OLD_1***"
CHAT_ID = 1853566764   # <-- замени на свой реальный ID

def handle_callback(callback):
    data = callback["data"]
    msg = callback["message"]
    chat_id = msg["chat"]["id"]
    if "approve_" in data:
        mix_name = data.replace("approve_","")
        # Здесь можно запустить публикацию или переместить файлы
        os.system(f"cp test_mix.mp4 final/{mix_name}.mp4")  # пример
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      json={"chat_id": chat_id, "text": f"✅ Микс *{mix_name}* утверждён и сохранён!", "parse_mode": "Markdown"})
    elif "reject_" in data:
        mix_name = data.replace("reject_","")
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      json={"chat_id": chat_id, "text": f"❌ Микс *{mix_name}* отклонён.", "parse_mode": "Markdown"})
    elif "preview_" in data:
        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                      json={"chat_id": chat_id, "text": "🎧 Отправляю фрагмент... (пока заглушка)"})

def main():
    offset = 0
    while True:
        try:
            resp = requests.get(f"https://api.telegram.org/bot{TOKEN}/getUpdates",
                                params={"offset": offset, "timeout": 30})
            for upd in resp.json()["result"]:
                offset = upd["update_id"] + 1
                if "callback_query" in upd:
                    handle_callback(upd["callback_query"])
        except Exception as e:
            print("Polling error:", e)
            time.sleep(5)

if __name__ == "__main__":
    main()
