import os
import time
import json
import re
import sqlite3
import subprocess
import requests

BASE_DIR = os.path.expanduser("~/AntiVavilon")
ENV_PATH = os.path.join(BASE_DIR, ".env")
DB_PATH = os.path.join(BASE_DIR, "a18_docflow.db")

def load_env():
    config = {}
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    config[k.strip()] = v.strip().strip('"').strip("'")
    return config

ENV = load_env()
TOKEN = ENV.get("TELEGRAM_BOT_TOKEN", "***REMOVED_A18_OLD_1***")
ADMIN_ID = ENV.get("TELEGRAM_ADMIN_CHAT_ID", "")
API_URL = f"https://api.telegram.org/bot{TOKEN}"

def notify_payment(inv_num, amount, client):
    if not ADMIN_ID:
        return
    msg = f"""💰 <b>АВТОМАТИЧЕСКАЯ ФИКСАЦИЯ ОПЛАТЫ KASPI!</b>

• Счёт: <code>{inv_num}</code>
• Поступило: <b>{amount:,} ₸</b>
• Контрагент: <b>{client}</b>
• Статус: 🟢 <b>PAID_AND_VERIFIED</b>

Пакет документов готов к отгрузке."""
    try:
        requests.post(f"{API_URL}/sendMessage", json={
            "chat_id": ADMIN_ID,
            "text": msg,
            "parse_mode": "HTML"
        }, timeout=5)
    except Exception:
        pass

def process_notifications():
    try:
        res = subprocess.check_output(["termux-notification-list"], stderr=subprocess.DEVNULL, timeout=5)
        notifications = json.loads(res.decode())
        for n in notifications:
            pkg = n.get("packageName", "").lower()
            text = f"{n.get('title', '')} {n.get('content', '')}".lower()
            
            # Проверяем уведомления от Kaspi
            if "kaspi" in pkg or "kaspi" in text or "пополнение" in text or "перевод" in text:
                match = re.search(r'(\d+[\s\d]*)\s*(?:₸|kzt|тенге)', text)
                if match:
                    raw_amount = match.group(1).replace(" ", "")
                    if raw_amount.isdigit():
                        amount = int(raw_amount)
                        # Ищем неоплаченный счет с соответствующей суммой
                        if os.path.exists(DB_PATH):
                            with sqlite3.connect(DB_PATH) as conn:
                                cur = conn.cursor()
                                cur.execute("SELECT invoice_num, counterparty FROM invoices WHERE status = 'UNPAID' AND amount_kzt = ? ORDER BY id DESC LIMIT 1", (amount,))
                                row = cur.fetchone()
                                if row:
                                    inv_num, client = row
                                    conn.execute("UPDATE invoices SET status = 'PAID_AND_VERIFIED', paid_at = CURRENT_TIMESTAMP WHERE invoice_num = ?", (inv_num,))
                                    conn.commit()
                                    notify_payment(inv_num, amount, client)
    except Exception:
        pass

if __name__ == "__main__":
    while True:
        process_notifications()
        time.sleep(15)
