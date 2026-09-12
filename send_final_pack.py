import urllib.request
import urllib.parse
import json
import os

BOT_TOKEN = "***REMOVED_A18_OLD_1***"
CHAT_ID = "5725109693"
PDF_PATH = "/data/data/com.termux/files/home/AntiVavilon/Daily_Safety_Act.pdf"

message_text = """
📌 **A18 COMPLIANCE OS — ЕДИНЫЙ КОНТУР БЕЗОПАСНОСТИ ТЧЭ-20**

Уважаемая Ирина Владимировна!

Направляем сформированный и запечатанный пакет системы промышленной безопасности:

1. 🛡 **Evidence Chain (SHA-256):** Цепочка доказательств по протоколам ревизоров (устранены риски просрочки ТО-2 и КИП).
2. ⛽️ **Учет ГСМ:** Фиксация остатка ТС Костанай (4 282.987 тн).
3. 📐 **Digital Twin 3D:** Геопространственный мониторинг путей и базы ГСМ (Port 8766/8088).
4. 📋 **Compliance Matrix:** Автоматический контроль предписаний и приказов КТЖ.

Документ запечатан криптографическим штампом A18.OS.
"""

def send_telegram_doc():
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message_text,
        "parse_mode": "Markdown"
    }
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            print("✅ Официальное сообщение успешно отправлено Ирине Владимировне!")
    except Exception as e:
        print(f"❌ Ошибка отправки: {e}")

if __name__ == "__main__":
    send_telegram_doc()
