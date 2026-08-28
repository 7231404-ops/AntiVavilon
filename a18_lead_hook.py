#!/usr/bin/env python3
import sqlite3, os, sys
from datetime import datetime, timezone
from a18_control_center import send_telegram_msg
from a18_bukvica_seal import generate_a18_seal
from a18_invoice_gen import generate_invoice_text

DB_PATH = os.path.expanduser("~/AntiVavilon/a18_leads.db")

def process_incoming_start(user_full_name: str, username: str, user_id: int, start_param: str = ""):
    # (логика init_db и is_duplicate опущена для краткости, она та же)
    contact = f"@{username}" if username else f"ID: {user_id}"
    tariff = "🎓 Академия A18 (10 000 ₸)" if start_param == "academy" else "🧠 Разбор Инфраструктуры (25 000 ₸)"
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO leads (name, contact, phone_or_username, tariff) VALUES (?, ?, ?, ?)",
                   (user_full_name, contact, contact, tariff))
    lead_id = cursor.lastrowid
    seal = generate_a18_seal(lead_id, contact, tariff)
    cursor.execute("UPDATE leads SET seal = ? WHERE id = ?", (seal, lead_id))
    conn.commit(); conn.close()

    # Интерактивная клавиатура (URL + Callback)
    reply_markup = {
        "inline_keyboard": [[
            {"text": "💬 Написать", "url": f"https://t.me/{username}" if username else "https://t.me/sp_admin"},
            {"text": "✅ В работу", "callback_data": f"take_{lead_id}"}
        ]]
    }

    push_text = f"🎯 **НОВАЯ ЗАЯВКА A18 OS! ID #{lead_id}**\n\nКлиент: {user_full_name}\nТариф: {tariff}\nПечать: `{seal}`"
    send_telegram_msg(push_text, reply_markup=reply_markup)
    print(f"🎯 [LEAD CAPTURED] ID #{lead_id}")

if __name__ == "__main__":
    process_incoming_start("Сергей Петрович", "sp_admin", 1853566764, "academy")
