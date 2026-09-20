#!/usr/bin/env python3
import sys
import sqlite3
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "antivavilon.db"

def get_order(order_id=None):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        if order_id:
            return cur.execute("SELECT * FROM commercial_artifacts WHERE id = ?", (order_id,)).fetchone()
        return cur.execute("SELECT * FROM commercial_artifacts WHERE status = 'ISSUED_UNPAID' ORDER BY id DESC LIMIT 1").fetchone()

order = get_order(sys.argv[1] if len(sys.argv) > 1 else None)
if not order:
    print("[-] Нет открытых ордеров ISSUED_UNPAID")
    sys.exit(1)

# Kaspi deep link формат перевода по номеру/реквизитам
# Параметры: сумма и примечание с печатью A18
pay_payload = f"https://kaspi.kz/pay?amount={order['price']}&comment={order['seal'][:8]}"

print("==================================================")
print(f"[*] ПЛАТЁЖНЫЙ QR ДЛЯ ОРДЕРА #{order['id']}")
print(f"[*] Клиент : {order['client']}")
print(f"[*] Сумма  : {order['price']} KZT")
print(f"[*] Печать : {order['seal']}")
print(f"[*] Ссылка : {pay_payload}")
print("==================================================")

try:
    import qrcode
    qr = qrcode.QRCode(border=1)
    qr.add_data(pay_payload)
    qr.make(fit=True)
    qr.print_ascii(invert=True)
except ImportError:
    print("\n[!] Модуль qrcode не установлен. Для отрисовки в терминале выполните: pip install qrcode")
    print(f"\nИли откройте ссылку вручную:\n{pay_payload}\n")
