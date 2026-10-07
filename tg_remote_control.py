#!/usr/bin/env python3
import time
import json
import urllib.request
import urllib.parse
import os
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN = "REDACTED_TG_TOKEN"
ALLOWED_CHAT_ID = "1853566764"
API_URL = f"https://api.telegram.org/bot{TOKEN}"
REPORT_FILE = os.path.join(BASE_DIR, "evidence_report.json")

def send_message(chat_id, text):
    try:
        url = f"{API_URL}/sendMessage"
        data = urllib.parse.urlencode({
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "Markdown"
        }).encode("utf-8")
        req = urllib.request.Request(url, data=data)
        urllib.request.urlopen(req, timeout=10)
    except Exception as e:
        print(f"Ошибка отправки: {e}")

def get_treasury_summary():
    try:
        if os.path.exists(REPORT_FILE):
            with open(REPORT_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            losses = d.get("loss_zones", [])
            total = sum(float(l.get("financial_damage_kzt", 0)) for l in losses)
            fee = total * 0.15
            root_hash = d.get("facts", [{}])[-1].get("hash", "Н/Д")[:16]
            return (
                f"💰 *КАЗНА УЗЛА A18.SYSTEMS*\n"
                f"• Доказанный ущерб: `{total:,.2f} KZT`\n"
                f"• Доля A18 (15% Success Fee): `{fee:,.2f} KZT`\n"
                f"• Корень SHA-256: `{root_hash}...`"
            )
    except Exception as e:
        return f"Ошибка расчета Казны: {e}"
    return "Данные отсутствуют"

def generate_evidence_summary():
    try:
        if os.path.exists(REPORT_FILE):
            with open(REPORT_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            facts = d.get("facts", [])
            return f"📊 *РЕЕСТР ДОКАЗАТЕЛЬСТВ*: зафиксировано {len(facts)} инцидентов."
    except Exception:
        pass
    return "Реестр пуст."

def poll():
    offset = 0
    print("[+] Пульт управления Telegram запущен и ожидает команды...")
    # send_message(ALLOWED_CHAT_ID, "🟢 *Контур A18 ONLINE*\nПульт управления активен на ст. Костанай.")
    
    while True:
        try:
            url = f"{API_URL}/getUpdates?offset={offset}&timeout=20"
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                for item in data.get("result", []):
                    offset = item["update_id"] + 1
                    msg = item.get("message", {})
                    chat_id = str(msg.get("chat", {}).get("id", ""))
                    text = msg.get("text", "").strip()

                    if chat_id != ALLOWED_CHAT_ID:
                        continue

                    if text in ["/status", "/ping"]:
                        send_message(chat_id, "⚡ *СТАТУС*: Все системы узла A18 работают в штатном режиме.")
                    elif text == "/treasury":
                        send_message(chat_id, get_treasury_summary())
                    elif text == "/report":
                        send_message(chat_id, generate_evidence_summary() + "\n\n" + get_treasury_summary())
                    elif text == "/audit":
                        subprocess.run(["python3", os.path.join(BASE_DIR, "a18_system_audit.py")])
                        send_message(chat_id, "📝 Системный аудит выполнен. Лог обновлен.")
        except Exception as e:
            time.sleep(3)

if __name__ == "__main__":
    poll()
