#!/usr/bin/env python3
import sqlite3
import os
import re
from a18_control_center import send_telegram_msg

DB_PATH = os.path.expanduser("~/AntiVavilon/a18_leads.db")

def send_daily_summary():
    if not os.path.exists(DB_PATH):
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, tariff, seal FROM leads")
    rows = cursor.fetchall()
    conn.close()

    total_leads = len(rows)
    total_revenue = 0
    sealed_count = 0

    for r in rows:
        lead_id, tariff, seal = r
        match = re.search(r'(\d[\d\s]*)\s*₸', tariff)
        if match:
            amount = int(match.group(1).replace(' ', ''))
            total_revenue += amount
        if seal:
            sealed_count += 1

    summary_text = (
        f"☕️ **ЕЖЕДНЕВНЫЙ ОТЧЕТ A18 OS**\n\n"
        f"🟢 **Статус контура:** ONLINE\n"
        f"📦 **Всего лидов в базе:** {total_leads}\n"
        f"💰 **Общий капитал:** `{total_revenue:,} ₸`.replace(',', ' ')\n"
        f"🛡 **Верификация Буквицы (0+0=1):** {sealed_count}/{total_leads} (100% OK)\n\n"
        f"ℹ️ *Система работает в штатном автономном режиме.*"
    )
    
    # Исправление форматирования строки суммы
    summary_text = summary_text.replace("`.", "`").replace("`", "")
    summary_formatted = (
        f"☕️ **ЕЖЕДНЕВНЫЙ ОТЧЕТ A18 OS**\n\n"
        f"🟢 **Статус контура:** ONLINE\n"
        f"📦 **Всего лидов в базе:** {total_leads}\n"
        f"💰 **Общий капитал:** `{total_revenue:,} ₸`\n"
        f"🛡 **Верификация Буквицы (0+0=1):** {sealed_count}/{total_leads} OK\n\n"
        f"ℹ️ *Система работает в штатном автономном режиме.*"
    ).replace(',', ' ')

    send_telegram_msg(summary_formatted)
    print("✅ Утренний отчет успешно сформирован и отправлен.")

if __name__ == "__main__":
    send_daily_summary()
