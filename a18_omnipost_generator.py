#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A18-OmniPost Generator
Генератор экспертного промо-контента по ТЧ-20 на базе Gemini API.
Затраты на контент: 0 KZT (Free Tier).
"""

import os
import sqlite3
import requests
import json
import random

ENV_PATH = os.path.expanduser("~/AntiVavilon/.env")
DB_PATH = os.path.expanduser("~/AntiVavilon/omnipost.db")

def get_secret(key_name):
    val = os.getenv(key_name, "")
    if not val and os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith(f"{key_name}="):
                    val = line.strip().split("=", 1)[1].strip('"\'')
                    break
    return val

THEMES = [
    "Преимущества суверенного контура телеметрии ТЧ-20 перед импортными решениями (ТУ-1 / ТУ-152)",
    "Экономическая модель 0+0=1: как промышленный мониторинг окупается с первого дня",
    "Технический регламент ТУ-152: контроль подлинности данных через SHA-256",
    "Автономная диагностика узла ТЧ-20 в полевых условиях без сторонней абонентской платы"
]

def generate_post_content():
    api_key = get_secret("GEMINI_API_KEY")
    theme = random.choice(THEMES)
    
    prompt = f"""
Напиши экспертный, лаконичный пост для Telegram-канала на тему:
"{theme}".

Требования:
- Автор: Контур 'АнтиВавилон' / Инженерная группа Давыдова С.П.
- Стиль: строгий, технический, без лишней 'воды' и инфоцыганства.
- Обязательно упомянуть: Узел ТЧ-20, ТУ-1 / ТУ-152, принцип 0+0=1, защита данных SHA-256.
- Призыв к действию (CTA): Изучить дашборд https://antivavilon-sap.surge.sh/executive_summary.html и обращаться к @Davydov_SP.
- Форматирование: использовать только стандартные HTML-теги: <b>, <i>, <code>.
- Длина: до 900 символов.
Выведи только текст поста без мета-комментариев.
"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4}
    }
    
    try:
        r = requests.post(url, json=payload, timeout=20)
        data = r.json()
        if "candidates" in data and len(data["candidates"]) > 0:
            return theme, data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print(f"[!] Gemini API Error: {e}")
        
    fallback_text = f"""<b>Узел мониторинга телеметрии ТЧ-20 (ТУ-1 / ТУ-152)</b>

Отказоустойчивый суверенный контур сбора и анализа данных.
• Архитектура 0 + 0 = 1: полное исключение аренды чужих сервисов
• Контроль подлинности: цифровая печать SHA-256
• Прямая интеграция: протоколы ТУ-1 и ТУ-152

📊 Боевой дашборд: https://antivavilon-sap.surge.sh/executive_summary.html
Связь с оператором: @Davydov_SP"""
    return theme, fallback_text

def push_to_queue():
    theme, content = generate_post_content()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO publications (title, content, target_channels, status) VALUES (?, ?, ?, 'pending')",
        (theme, content, "telegram")
    )
    conn.commit()
    conn.close()
    print(f"✅ Новый пост на тему '{theme}' поставлен в очередь.")

if __name__ == "__main__":
    push_to_queue()
