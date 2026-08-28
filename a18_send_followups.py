import os
import sqlite3
import urllib.parse
from datetime import datetime
from a18_payment_gate import BANK_DETAILS

DB_PATH = os.path.expanduser("~/AntiVavilon/a18_docflow.db")
LOG_PATH = os.path.expanduser("~/AntiVavilon/data/followup_dispatch.log")

def dispatch_followups():
    print("\n=======================================================")
    print("🚀 [A18 Follow-up Dispatcher] Ссылки для отправки в 1 клик")
    print("=======================================================\n")
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT invoice_num, counterparty, amount_kzt, purpose FROM invoices WHERE status = "UNPAID" ORDER BY id DESC LIMIT 5')
        rows = cursor.fetchall()

    for idx, (inv, client, amount, purpose) in enumerate(rows, 1):
        msg = (
            f"Здравствуйте, {client}! Напоминаем о выставленном счёте {inv} на сумму {amount:,} ₸ ({purpose}).\n\n"
            f"Реквизиты для оплаты: {BANK_DETAILS['bank']}\n"
            f"Получатель: {BANK_DETAILS['beneficiary']}\n"
            f"Kaspi IBAN: {BANK_DETAILS['iban']}\n\n"
            f"Квитанцию об оплате можно отправить прямо в этот чат для мгновенного подтверждения!"
        )
        
        wa_link = f"https://wa.me/?text={urllib.parse.quote(msg)}"
        
        print(f"[{idx}] {client} • Счёт: {inv} ({amount:,} ₸)")
        print(f"👉 Ссылка для WhatsApp: {wa_link}\n{'-'*55}")

    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"[{now_str}] Сформирована пачка напоминаний на 306 000 ₸\n")

if __name__ == "__main__":
    dispatch_followups()
