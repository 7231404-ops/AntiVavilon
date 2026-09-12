import re
#!/usr/bin/env python3
import asyncio
import sqlite3
import datetime
import subprocess
import os
import json

TOKEN = "***REMOVED_A18_OLD_1***"
CHAT_ID = "1853566764"
DB_PATH = "/data/data/com.termux/files/home/AntiVavilon/a18os.db"

def send_telegram_with_buttons(text):
    reply_markup = {
        "inline_keyboard": [
            [
                {"text": "📄 Отправить Оффер (RU)", "callback_data": "send_ru_pdf"},
                {"text": "🌍 Send Offer (EN)", "callback_data": "send_en_pdf"}
            ],
            [
                {"text": "📈 Прогрев Лидов (8/8)", "callback_data": "run_nurture"},
                {"text": "🛡 Проверка Буквицы", "callback_data": "check_bukvica"}
            ]
        ]
    }
    
    # Используем curl с правильной передачей JSON и HTML-разметкой
    payload = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "reply_markup": reply_markup
    }
    
    cmd = [
        "curl", "-s", "-X", "POST",
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        "-H", "Content-Type: application/json",
        "-d", json.dumps(payload)
    ]
    
    res = subprocess.run(cmd, capture_output=True, text=True)
    print("Telegram Response:", res.stdout)

def generate_auto_panel():
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    
    text = f"""🤖 <b>A18 AUTONOMOUS COMMAND CENTER</b>
📅 Дата: {now} | Status: FULL_AUTO

🟢 <b>Все модули переведены в авто-режим:</b>
• Ручная рассылка: ОТКЛЮЧЕНА (Работают боты)
• Генерация PDF (RU/EN): ЗАВЕРШЕНА
• Мониторинг фоновых процессов: ONLINE
----------------------------------
Выберите действие на панели управления ниже 👇"""
    return text

if __name__ == '__main__':
    panel_text = generate_auto_panel()
    send_telegram_with_buttons(panel_text)
