import sys
import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.expanduser("~/AntiVavilon/antivavilon.db")

def register_order(service_code: str, client: str, details: str = ""):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("SELECT title, price_kzt FROM treasury_services WHERE service_code = ? AND active = 1", (service_code,))
    service = cur.fetchone()
    if not service:
        conn.close()
        print(f"[-] Ошибка: Услуга '{service_code}' не найдена или неактивна в treasury_services.")
        sys.exit(1)

    title, price = service
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    order_id = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    cur.execute("""
        INSERT INTO orders (order_id, service_code, client_name, amount_kzt, created_at, status, details)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (order_id, service_code, client, price, now_str, "ISSUED_CONFIRMED", details or title))

    conn.commit()
    conn.close()

    print(f"[+] Ордер зафиксирован: {order_id}")
    print(f"    Клиент : {client}")
    print(f"    Услуга : {title}")
    print(f"    Сумма  : {price:,} KZT".replace(",", " "))
    print(f"    Статус : ISSUED_CONFIRMED (ст. 395 ГК РК)")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование: python3 add_order.py <КОД_УСЛУГИ> <КЛИЕНТ> [ПРИМЕЧАНИЕ]")
        print("Доступные коды: CERT_MATRIX, NODE_DEPLOY, RADIO_AD_MON")
        sys.exit(1)

    code = sys.argv[1].upper()
    client_name = sys.argv[2]
    note = sys.argv[3] if len(sys.argv) > 3 else ""
    register_order(code, client_name, note)
