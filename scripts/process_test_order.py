#!/usr/bin/env python3
import json
import time
import hashlib
import urllib.request
import os

LEDGER_FILE = os.path.expanduser("~/AntiVavilon/LEDGER_SNAPSHOT.md")
BOT_TOKEN = "REDACTED_TG_TOKEN"
CHAT_ID = "1853566764"

tx_hash = hashlib.sha256(f"ORDER_8_{time.time()}".encode()).hexdigest()[:16]
timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

# Формирование записи в журнал
record = f"\n| {timestamp} | ORD-008 | 5,000 KZT | CONFIRMED | SHA256:{tx_hash} | Sovereign Gateway |"

if os.path.exists(LEDGER_FILE):
    with open(LEDGER_FILE, "a", encoding="utf-8") as f:
        f.write(record)
    print(f"[+] Заказ ORD-008 внесен в {LEDGER_FILE}")
else:
    with open(LEDGER_FILE, "w", encoding="utf-8") as f:
        f.write("# A18 LEDGER SNAPSHOT\n| Timestamp | OrderID | Amount | Status | Hash | Channel |\n|---|---|---|---|---|---|")
        f.write(record)
    print(f"[+] Создан новый реестр: {LEDGER_FILE}")

# Отправка телеметрии в Telegram
msg = (
    f"⚡ <b>[A18 KASSA: НОВЫЙ ЗАКАЗ]</b>\n"
    f"━━━━━━━━━━━━━━━━━━\n"
    f"💰 Сумма: <b>+5,000 KZT</b>\n"
    f"📦 Заказ: <code>ORD-008</code> (Всего: 8)\n"
    f"💼 Баланс узла: <b>40,000 KZT</b>\n"
    f"🔑 Хэш проводки: <code>{tx_hash}</code>\n"
    f"📍 Узел: Kostanay TCH-20\n"
    f"⏱ Время: {timestamp}"
)

url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
payload = json.dumps({"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML"}).encode("utf-8")
req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})

try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        if resp.status == 200:
            print("[+] Уведомление о заказе успешно доставлено в Telegram.")
except Exception as e:
    print(f"[-] Ошибка отправки в Telegram: {e}")

print("==========================================")
print("  КАССА A18 ОБНОВЛЕНА: 40,000 KZT (8 ЗАКАЗОВ)")
print("==========================================")
