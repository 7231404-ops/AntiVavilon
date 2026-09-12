import urllib.request
import urllib.parse
import json
import os

# Telegram Bot Token & Target Chat ID
BOT_TOKEN = "***REMOVED_A18_OLD_1***"  # Замените при необходимости на ваш активный токен
CHAT_ID = "5725109693"

caption_text = """
📌 **A18.SYSTEMS — КОНСОЛИДИРОВАННЫЙ ОТЧЕТ И ДОКУМЕНТООБОРОТ**

Уважаемая Ирина Владимировна!

Направляем полный пакет цифрового учета и промышленной безопасности:
1. 📊 **Цифровой журнал документооборота:** Учет ТО-1/ТО-2, контрольно-инструкторских поездок (КИП) с SHA-256 хэшированием.
2. ⛽️ **Учет ГСМ:** Баланс дизельного топлива склада ТС Костанай (4 282.987 тн).
3. 📐 **Digital Twin 3D:** Геопространственная модель базы ГСМ ст. Костанай-2.
4. 🛡️ **A18 Human Reliability:** Контур контроля здоровья и утомления смен (Приказ № 987-ЦЗ).

---
*Сформировано системой A18.OS в автономном режиме (Zero-Cloud).*
"""

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    }
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            print("✅ Текстовое сообщение успешно отправлено Ирине Владимировне!")
    except Exception as e:
        print(f"❌ Ошибка отправки сообщения: {e}")

if __name__ == "__main__":
    send_message(CHAT_ID, caption_text)
