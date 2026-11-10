import os
import urllib.request
import json

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID", "1853566764")

if not BOT_TOKEN:
    print("[A18 ERROR] Переменная BOT_TOKEN не задана в окружении!")
    exit(1)

def process_lead(lead_type, amount):
    rate = 0.05 if amount > 1000000 else 0.08
    margin = amount * rate
    return {
        "status": "QUALIFIED",
        "lead_type": lead_type,
        "amount": amount,
        "calculated_margin": margin,
        "action": "SEND_INVOICE"
    }

def send_alert(lead_data):
    msg = (
        "⚡️ A18 FIN_CORE • Квалифицирован новый лид\n\n"
        f"• Тип: {lead_data['lead_type']}\n"
        f"• Объём сделки: {lead_data['amount']:,.2f} ₸\n"
        f"• Расчётная маржа: {lead_data['calculated_margin']:,.2f} ₸\n"
        f"• Действие: {lead_data['action']}\n"
        "• Статус: Автоматически подтверждён"
    )
    
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = json.dumps({"chat_id": CHAT_ID, "text": msg}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req) as resp:
            res = resp.read().decode("utf-8")
            print(f"[A18 OK] Уведомление доставлено в пульт Telegram: {res}")
    except Exception as e:
        print(f"[A18 ERROR] Ошибка отправки: {e}")

if __name__ == "__main__":
    lead = process_lead("B2B_FINANCE", 2500000)
    print(f"[A18 FIN_CORE] Лид обработан: {lead}")
    send_alert(lead)
