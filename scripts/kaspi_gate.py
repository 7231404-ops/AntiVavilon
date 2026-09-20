#!/usr/bin/env python3
"""
A18 KASPI AUTONOMOUS GATEWAY (0+0=1)
Автоматический перехват Kaspi Push -> Сверка ордера -> Выдача сертификата
"""
import json
import subprocess
import sqlite3
import re
import time
import os
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "antivavilon.db"
SEEN_FILE = BASE_DIR / "data" / "seen_notifications.json"

SEEN_FILE.parent.mkdir(parents=True, exist_ok=True)
if not SEEN_FILE.exists():
    SEEN_FILE.write_text("[]")

def get_recent_notifications():
    """Считывает входящие уведомления через Termux API"""
    try:
        res = subprocess.run(["termux-notification-list"], capture_output=True, text=True, timeout=5)
        if res.returncode == 0 and res.stdout.strip():
            return json.loads(res.stdout)
    except Exception:
        pass
    return []

def extract_kaspi_payment(content):
    """
    Парсит уведомления Kaspi.kz:
    Пример: 'Пополнение: 5 000 ₸ от Иван И.' или 'Перевод 5000 ₸'
    """
    # Поиск суммы
    match_sum = re.search(r'(\d[\d\s]*)\s*(?:₸|KZT|тг)', content, re.IGNORECASE)
    if not match_sum:
        return None
    raw_amount = match_sum.group(1).replace(" ", "").replace("\xa0", "")
    try:
        amount = int(raw_amount)
    except ValueError:
        return None

    # Поиск отправителя (если есть)
    sender_match = re.search(r'от\s+([A-Za-zА-Яа-яӘәІіҢңҒғҮүҰұҚқӨөҺһ\s\.]+)', content, re.IGNORECASE)
    sender = sender_match.group(1).strip() if sender_match else "Unknown"

    return {"amount": amount, "sender": sender}

def process_paid_order(order_id, client_name, seal):
    """Переводит ордер в статус PAID и триггерит выдачу сертификата"""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("UPDATE commercial_artifacts SET status = 'PAID' WHERE id = ?", (order_id,))
        conn.commit()

    print(f"[✔] ОРДЕР #{order_id} ({client_name}) АВТО-ОПЛАЧЕН. Пломба: {seal}")

    # Триггер генератора сертификата и отправки через remote_bot
    subprocess.run([
        "python3", "-c",
        f"""
import sys
sys.path.insert(0, '{BASE_DIR}')
try:
    import remote_bot
    remote_bot.handle_payment_confirmation(chat_id=None, order_id={order_id})
except Exception as e:
    print('[-] Ошибка уведомления бота:', e)
"""
    ], cwd=str(BASE_DIR))

def run_cycle():
    seen_ids = set(json.loads(SEEN_FILE.read_text()))
    notifications = get_recent_notifications()

    for notif in notifications:
        notif_id = str(notif.get("id"))
        pkg = notif.get("packageName", "")
        text = f"{notif.get('title', '')} {notif.get('content', '')}"

        if notif_id in seen_ids:
            continue

        # Фильтруем пуши Kaspi
        if "kaspi" in pkg.lower() or "пополнение" in text.lower() or "перевод" in text.lower():
            pay_info = extract_kaspi_payment(text)
            if pay_info and pay_info["amount"] >= 5000:
                print(f"[*] Перехвачен платеж Kaspi: {pay_info['amount']} KZT от {pay_info['sender']}")

                # Ищем подходящий открытый заказ в базе
                with sqlite3.connect(DB_PATH) as conn:
                    conn.row_factory = sqlite3.Row
                    cur = conn.cursor()
                    order = cur.execute(
                        "SELECT id, client, seal FROM commercial_artifacts WHERE status = 'ISSUED_UNPAID' ORDER BY id ASC LIMIT 1"
                    ).fetchone()

                    if order:
                        process_paid_order(order["id"], order["client"], order["seal"])
                    else:
                        print("[!] Платеж получен, но нет активных ордеров со статусом ISSUED_UNPAID.")

        seen_ids.add(notif_id)

    # Сохраняем последние 100 обработанных ID уведомлений
    SEEN_FILE.write_text(json.dumps(list(seen_ids)[-100:]))

if __name__ == "__main__":
    import time
    print('[*] Kaspi Gateway демон запущен (интервал 5 сек)...', flush=True)
    while True:
        try:
            run_cycle()
        except Exception as e:
            print(f'[-] Ошибка цикла шлюза: {e}', flush=True)
        time.sleep(5)
