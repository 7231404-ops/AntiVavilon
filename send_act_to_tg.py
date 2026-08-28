import requests
import os
import re

PDF_PATH = "/data/data/com.termux/files/home/AntiVavilon/Daily_Safety_Act.pdf"
CORE_PATH = "/data/data/com.termux/files/home/AntiVavilon/telegram_core.py"
CHAT_ID = "1853566764"

def get_token():
    if os.path.exists(CORE_PATH):
        with open(CORE_PATH, "r", encoding="utf-8") as f:
            text = f.read()
            # Ищем токен вида 123456789:AAA... в коде
            match = re.search(r'(\d+:[A-Za-z0-9_-]{35,})', text)
            if match:
                return match.group(1)
    return None

def send_pdf():
    if not os.path.exists(PDF_PATH):
        print("⚠️ Файл PDF не найден. Сначала запустите daily_act_generator.py")
        return

    token = get_token()
    if not token:
        print("⚠️ Не удалось автоматически прочитать токен из telegram_core.py")
        return

    url = f"https://api.telegram.org/bot{token}/sendDocument"
    with open(PDF_PATH, "rb") as f:
        response = requests.post(
            url, 
            data={"chat_id": CHAT_ID, "caption": "📄 СУТОЧНЫЙ АКТ БЕЗОПАСНОСТИ A18.OS (Запечатано SHA-256)"}, 
            files={"document": f}
        )

    if response.status_code == 200:
        print("✅ Акт успешно отправлен в ваш Telegram!")
    else:
        print(f"⚠️ Ошибка отправки: {response.text}")

if __name__ == "__main__":
    send_pdf()
