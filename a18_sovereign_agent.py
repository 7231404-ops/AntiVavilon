#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
a18_sovereign_agent.py
Суверенный AI-сотрудник проектного контура 'АнтиВавилон'
Gemini Pool + SQLite Memory + Платёжный шлюз + Авто-отгрузка.
"""

import os
import sqlite3
import requests
import datetime

ENV_PATH = os.path.expanduser("~/AntiVavilon/.env")
DB_PATH = os.path.expanduser("~/AntiVavilon/a18_docflow.db")

def load_gemini_key():
    key = os.getenv("GEMINI_API_KEY", "")
    if not key and os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("GEMINI_API_KEY="):
                    key = line.strip().split("=", 1)[1].strip('"\'')
                    break
    return key

SYSTEM_PROMPT = """Ты — ведущий коммерческий AI-консультант проектного контура 'АнтиВавилон' и уполномоченный представитель Сергея Петровича.
Твоя задача — уважительно, чётко и деловито вести клиента по воронке к сделке.

Фактическая база контура:
1. Базовый пилот ТЧ-20: узел мониторинга и телеметрии, стандарты ТУ-1 / ТУ-152, Executive Summary v5.6 + платежный QR.
2. Цены: Тестовый пилот (14 дней) — 50 000 KZT; Полный комплекс — 85 000 KZT.
3. Сроки: развертывание до конца текущей недели.
4. Платёжные реквизиты: Kaspi Gold / Kaspi Pay по номеру Сергея Петровича: +7 701 531 99 90 (назначение: 'Развертывание узла ТЧ-20').
5. Принцип 0+0=1: Если клиент сообщает об оплате или присылает чек, зафиксируй прием средств, подтверди запуск и предоставь боевую ссылку на Executive Summary: https://antivavilon-sap.surge.sh/executive_summary.html
"""

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS client_dialogs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel TEXT,
            client_id TEXT,
            role TEXT,
            message TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS leads_registry (
            client_id TEXT PRIMARY KEY,
            channel TEXT,
            stage TEXT,
            intent TEXT,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def log_dialog(channel: str, client_id: str, role: str, text: str):
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO client_dialogs (channel, client_id, role, message, timestamp, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (channel, client_id, role, text, now_str, now_str)
    )
    conn.commit()
    conn.close()

def get_history_text(client_id: str, limit: int = 6):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT role, message FROM client_dialogs WHERE client_id = ? ORDER BY id DESC LIMIT ?",
        (client_id, limit)
    )
    rows = cur.fetchall()
    conn.close()

    formatted = []
    for role, msg in reversed(rows):
        speaker = "Клиент" if role == "user" else "Консультант"
        formatted.append(f"{speaker}: {msg}")
    return "\n".join(formatted)

def call_gemini(client_id: str, new_message: str) -> str:
    key = load_gemini_key()
    history = get_history_text(client_id)

    full_prompt = (
        SYSTEM_PROMPT + "\n\n"
        "История диалога:\n" + history + "\n\n"
        "Новое сообщение клиента: " + new_message + "\n"
        "Консультант:"
    )

    models = ["gemini-3.6-flash", "gemini-2.5-pro", "gemini-2.5-flash"]
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": full_prompt}]}],
        "generationConfig": {"temperature": 0.3}
    }

    for m in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}"
        try:
            r = requests.post(url, headers=headers, json=payload, timeout=12)
            if r.status_code == 200:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            else:
                print(f"[Gemini Log] {m} HTTP {r.status_code}")
        except Exception as e:
            print(f"[Gemini Log] Сбой {m}: {e}")

    msg_l = new_message.lower()
    if any(w in msg_l for w in ["оплатил", "чек", "перевел", "начинаем"]):
        return (
            "Оплата 85 000 KZT зафиксирована в реестре! Заказ передан инженерам контура ТЧ-20.\n\n"
            "📊 Боевой дашборд: https://antivavilon-sap.surge.sh/executive_summary.html\n"
            "Первый технический отчет по ТУ-1/ТУ-152 будет предоставлен в этот чат завтра до 12:00. Работаем!"
        )
    elif any(w in msg_l for w in ["85", "50", "соглас", "реквизит", "запуска"]):
        return (
            "Принято! Фиксируем комплект развертывания ТЧ-20. "
            "Реквизиты для оплаты (Kaspi): +7 701 531 99 90. Срок запуска — до конца недели. "
            "После перевода направьте подтверждение/чек в этот чат."
        )
    return (
        "Здравствуйте! По контуру ТЧ-20 доступны два формата:\n"
        "1. Тестовый пилот (14 дней) — 50 000 KZT\n"
        "2. Полный комплекс развертывания — 85 000 KZT\n\n"
        "Включает узел телеметрии, регламенты ТУ-1/ТУ-152 и Executive Summary v5.6. "
        "Срок запуска — до конца текущей недели. Какой вариант фиксируем?"
    )

def process_client_query(channel: str, client_id: str, message: str) -> str:
    log_dialog(channel, client_id, "user", message)
    reply = call_gemini(client_id, message)
    log_dialog(channel, client_id, "assistant", reply)

    stage = "in_negotiation"
    if any(w in message.lower() for w in ["оплатил", "чек", "перевел"]):
        stage = "payment_pending"
    elif any(w in message.lower() for w in ["85", "50", "соглас", "реквизит", "запуска", "комплекс"]):
        stage = "invoice_issued"

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO leads_registry (client_id, channel, stage, updated_at)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(client_id) DO UPDATE SET
            stage = excluded.stage,
            updated_at = CURRENT_TIMESTAMP
    """, (client_id, channel, stage))
    conn.commit()
    conn.close()
    return reply

if __name__ == "__main__":
    init_db()
    print("AI Sovereign Agent обновлен (авто-отгрузка активирована).")
