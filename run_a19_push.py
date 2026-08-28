import json
import os
import sqlite3
from datetime import datetime

PIPELINE_FILE = os.path.expanduser('~/AntiVavilon/pipeline.json')

def push_hot_leads():
    if not os.path.exists(PIPELINE_FILE):
        print("❌ pipeline.json не найден")
        return

    with open(PIPELINE_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    print("🚀 [A19 PUSH ENGINE] АКТИВАЦИЯ ДОЖИМА HOT-ЛИДОВ")
    print("-" * 45)
    
    for lead in data.get("leads", []):
        if lead.get("status") in ["IN_PROGRESS", "ANSWERED"]:
            print(f"🎯 Лид: {lead['name']} | Сумма: {lead['amount']:,} ₸")
            print(f"💬 Действие: Отправка КП + Схема интеграции A20")
            print(f"📲 Канал: WhatsApp Rotator (A22) + Telegram Notify")
            print("-" * 45)

if __name__ == '__main__':
    push_hot_leads()
