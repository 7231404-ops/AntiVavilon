import os
import json
import time
import requests
from datetime import datetime

PIPELINE_FILE = os.path.expanduser('~/AntiVavilon/pipeline.json')
TELEGRAM_TOKEN_FILE = os.path.expanduser('~/AntiVavilon/telegram_bot_token.txt')

def get_telegram_token():
    if os.path.exists(TELEGRAM_TOKEN_FILE):
        with open(TELEGRAM_TOKEN_FILE, 'r') as f:
            return f.read().strip()
    return ""

def notify_operator(lead_name, time_slot="15:00"):
    token = get_telegram_token()
    # Замените CHAT_ID на ваш персональный ID в Telegram, если требуется
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    text = (
        f"🔥 <b>A19 AUTO-CLOSE: ЛИД ГОТОВ К ЗВОНКУ!</b>\n\n"
        f"🏢 <b>Клиент:</b> {lead_name}\n"
        f"⏰ <b>Предложенное время:</b> {time_slot}\n"
        f"📊 <b>Статус:</b> Дожим отправлен, ждём подтверждения."
    )
    # Отправка уведомления оператору
    try:
        requests.post(url, data={"chat_id": "8258504555", "text": text, "parse_mode": "HTML"}, timeout=5)
    except Exception:
        pass

def process_answered_leads():
    if not os.path.exists(PIPELINE_FILE):
        return
        
    try:
        with open(PIPELINE_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        updated = False
        for lead in data.get("leads", []):
            if lead.get("status") == "ANSWERED" and not lead.get("followup_sent"):
                # Имитация отправки авто-дожима через WA Gateway
                print(f"[🔥 A19] Отправка сообщения авто-дожима клиенту: {lead.get('name')}")
                
                # Текст дожима:
                # "Здравствуйте! Это A18 по поводу автоматизации. Могу показать 30-сек демо? Удобно созвониться сегодня в 15:00 или 17:00?"
                
                lead["followup_sent"] = True
                lead["followup_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                lead["status"] = "IN_PROGRESS"
                updated = True
                
                # Уведомляем оператора
                notify_operator(lead.get("name"))
                
        if updated:
            with open(PIPELINE_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                
    except Exception as e:
        print(f"[❌ A19 ERROR]: {e}")

if __name__ == '__main__':
    process_answered_leads()
