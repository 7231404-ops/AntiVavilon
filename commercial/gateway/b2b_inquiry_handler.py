#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18: B2B Incoming Feedback & Lead Interceptor
Фиксация откликов и маршрутизация в CRM / канал управления
"""

import os
import json
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
CRM_FILE = ROOT_DIR / "data" / "crm" / "partners_leads.jsonl"
ENV_FILE = ROOT_DIR / ".control_channel.env"

B2B_KEYWORDS = [
    "кп", "предложен", "автоматизац", "склад", "логистик", "стоимост",
    "цена", "внедрен", "сотрудничеств", "договор", "счет", "интеграц",
    "erp", "учет", "тариф", "созвон", "презентац", "пилот", "демо"
]

def get_control_credentials():
    token = ""
    chat_id = "1853566764"
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                token = line.split("=", 1)[1].strip().strip('"').strip("'")
            elif line.startswith("TELEGRAM_CHAT_ID="):
                chat_id = line.split("=", 1)[1].strip().strip('"').strip("'")
    return token, chat_id

def is_b2b_inquiry(text):
    low = text.lower()
    # Проверяем ключевые термины
    if any(kw in low for kw in B2B_KEYWORDS):
        return True
    # Если вопрос длиннее 3 слов и содержит вопросительные маркеры
    words = low.split()
    if len(words) >= 3 and any(q in low for q in ["как", "сколько", "можно", "где", "когда", "добрый"]):
        return True
    return False

def record_hot_inquiry(user_info, text, send_message_func):
    chat_id = user_info.get("id")
    username = user_info.get("username", "")
    first_name = user_info.get("first_name", "Клиент")
    last_name = user_info.get("last_name", "")
    full_name = f"{first_name} {last_name}".strip()

    lead_record = {
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "lead_id": f"tg_{chat_id}",
        "company": f"B2B Контрагент (@{username})" if username else f"TG: {full_name}",
        "vacancy": "Входящий B2B запрос",
        "region": "Костанай / Казахстан",
        "salary": "N/A",
        "url": f"https://t.me/{username}" if username else f"tg://user?id={chat_id}",
        "score": 100,
        "email": "",
        "phone": "",
        "category": "HOT_B2B_INQUIRY",
        "task_summary": text,
        "status": "HOT_INQUIRY"
    }

    # Запись в CRM
    CRM_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CRM_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(lead_record, ensure_ascii=False) + "\n")

    # Ответ клиенту
    client_reply = (
        "🤝 <b>Благодарим за обращение в Citadel A18 / AntiVavilon!</b>\n\n"
        "Ваш запрос по автоматизации и B2B-интеграции передан напрямую инженеру внедрения.\n"
        "Мы изучим специфику вашей задачи и подготовим расчет архитектуры в ближайшее время."
    )
    send_message_func(chat_id, client_reply)

    # Алерт в канал управления
    token, admin_chat_id = get_control_credentials()
    if token and admin_chat_id:
        user_link = f"@{username}" if username else f"<a href='tg://user?id={chat_id}'>{full_name}</a>"
        alert_msg = (
            "🔥 <b>[ВХОДЯЩИЙ B2B ОТКЛИК // HOT INQUIRY]</b>\n"
            f"👤 <b>От:</b> {user_link} (ID: <code>{chat_id}</code>)\n"
            f"📅 <b>Время:</b> {lead_record['ts']}\n\n"
            f"💬 <b>Сообщение:</b>\n<i>«{text}»</i>\n\n"
            "⚡ <i>Запись добавлена в CRM со статусом HOT_INQUIRY (100 баллов).</i>"
        )
        send_message_func(admin_chat_id, alert_msg)
