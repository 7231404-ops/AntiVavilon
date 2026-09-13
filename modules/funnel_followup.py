#!/usr/bin/env python3
import sqlite3
import os
import requests
from datetime import datetime, timedelta

BASE_DIR = "/data/data/com.termux/files/home/AntiVavilon"
DB_PATH = f"{BASE_DIR}/data/mustang_depot.db"
ENV_PATH = f"{BASE_DIR}/.env"

BOT_TOKEN = None
if os.path.exists(ENV_PATH):
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("TELEGRAM_BOT_TOKEN=") or line.startswith("BOT_TOKEN="):
                BOT_TOKEN = line.strip().split("=", 1)[1].replace('"', '').replace("'", "")
                break

def send_followups():
    if not BOT_TOKEN or not os.path.exists(DB_PATH):
        return

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            full_name TEXT,
            step TEXT,
            status TEXT DEFAULT 'new',
            created_at DATETIME,
            updated_at DATETIME
        )
    """)

    threshold = (datetime.now() - timedelta(hours=24)).strftime('%Y-%m-%d %H:%M:%S')
    cur.execute("SELECT user_id, full_name FROM leads WHERE status = 'new' AND created_at <= ?", (threshold,))
    leads = cur.fetchall()

    for user_id, name in leads:
        lead_name = name if name else "друг"
        msg = (
            f"Привет, {lead_name}! 👋\n\n"
            "Вы интересовались запуском комплекса A18.\n"
            "Чтобы старт был максимально выгодным, за вами закреплена **скидка 10%** "
            "или **бесплатный модуль авто-аналитики** при подтверждении сегодня.\n\n"
            "Остались вопросы? Напишите сюда — подключим инженера."
        )
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        try:
            resp = requests.post(url, json={"chat_id": user_id, "text": msg, "parse_mode": "Markdown"}, timeout=10)
            if resp.status_code == 200:
                cur.execute("UPDATE leads SET status = 'followup_sent', updated_at = ? WHERE user_id = ?",
                            (datetime.now().isoformat(), user_id))
        except Exception:
            pass

    conn.commit()
    conn.close()

if __name__ == "__main__":
    send_followups()
