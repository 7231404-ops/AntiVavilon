import sys
import os
import requests

env_vars = {}
if os.path.exists(".env"):
    with open(".env", "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                env_vars[k.strip()] = v.strip().strip("\"'")

TELEGRAM_BOT_TOKEN = env_vars.get("TELEGRAM_BOT_TOKEN") or os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = env_vars.get("TELEGRAM_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")

def send_file(file_path):
    if not os.path.exists(file_path):
        print(f"❌ Файл {file_path} не найден!")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    msg_text = f"📩 *ГОТОВОЕ КП ДЛЯ КЛИЕНТА:*\n```text\n{text}\n```"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": msg_text, "parse_mode": "Markdown"}
    
    try:
        res = requests.post(url, json=payload, timeout=10)
        if res.status_code == 200:
            print("🚀 [SEND PROPOSAL] Сформированное КП успешно отправлено в Telegram!")
        else:
            print("❌ Ошибка отправки:", res.text)
    except Exception as e:
        print("❌ Ошибка сети/запроса:", e)

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "data/proposals/proposal_ТОО_РЕМСЕРВИС_5.txt"
    send_file(path)
