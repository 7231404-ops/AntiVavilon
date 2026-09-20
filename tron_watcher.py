import requests
import sqlite3
import random
import os
import time

WALLET_TRC20 = "TT7xc1UKAKViPbVhCmQLHBCtFAhr3N6THD"
USDT_CONTRACT = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"
DB_PATH = os.path.expanduser("~/AntiVavilon/antivavilon.db")
TOKEN = "***REMOVED_A18_OLD_1***"
API_URL = f"https://api.telegram.org/bot{TOKEN}"

session = requests.Session()

def tg_send(chat_id, text):
    try:
        session.post(f"{API_URL}/sendMessage", json={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}, timeout=10)
    except Exception as e:
        print(f"[TG Error]: {e}")


def append_to_ledger(tx_id, amount_usdt=10):
    ledger_file = os.path.expanduser("~/AntiVavilon/LEDGER_SNAPSHOT.md")
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    next_num = 9
    if os.path.exists(ledger_file):
        try:
            with open(ledger_file, "r", encoding="utf-8") as f:
                lines = [l for l in f if "ORD-" in l]
                if lines:
                    last_line = lines[-1]
                    m = re.search(r'ORD-(\d+)', last_line)
                    if m:
                        next_num = int(m.group(1)) + 1
        except Exception:
            pass
    order_id = f"ORD-{next_num:03d}"
    short_hash = f"SHA256:{tx_id[:8]}" if tx_id else f"SHA256:tron_{int(time.time())}"
    entry = f"| {timestamp} | {order_id} | 5,000 KZT | CONFIRMED | {short_hash} | TRON TRC20 |
"
    try:
        with open(ledger_file, "a", encoding="utf-8") as f:
            f.write(entry)
        print(f"[+] Ledger updated with {order_id}")
    except Exception as e:
        print(f"[-] Ledger write error: {e}")

def deliver_product(chat_id, prod_type, order_code):
    append_to_ledger(order_code)
    if prod_type == "l1":
        msg = (
            "🎉 *ОПЛАТА USDT ПОДТВЕРЖДЕНА В СЕТИ TRON!*\n\n"
            "📜 *ДОСТУП К БАЗЕ ЗНАНИЙ ОТКРЫТ*\n"
            "🔗 https://t.me/+anti_vavilon_knowledge_base"
        )
    elif prod_type == "l2":
        msg = (
            "🎉 *ОПЛАТА USDT ПОДТВЕРЖДЕНА В СЕТИ TRON!*\n\n"
            f"🔑 Узловой ключ: `uNode-{random.getrandbits(64):016x}`\n"
            "📡 Порт Utopia: `19000`"
        )
    else:
        msg = (
            "🎉 *ОПЛАТА USDT ПОДТВЕРЖДЕНА В СЕТИ TRON!*\n\n"
            f"Номер ордера: `{order_code}`. Инженер готовит узел под ключ."
        )
    tg_send(chat_id, msg)

def check_incoming_transfers():
    url = f"https://api.trongrid.io/v1/accounts/{WALLET_TRC20}/transactions/trc20"
    params = {
        "only_to": "true",
        "contract_address": USDT_CONTRACT,
        "limit": 10
    }
    try:
        res = session.get(url, params=params, timeout=15)
        if res.status_code != 200:
            return
        data = res.json().get("data", [])
    except Exception:
        return

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT order_code, amount_usd, chat_id, product_type FROM invoices WHERE status = 'PENDING'")
    pending_orders = cur.fetchall()

    if not pending_orders:
        conn.close()
        return

    for tx in data:
        value_raw = int(tx.get("value", 0))
        amount_received = round(value_raw / 1_000_000.0, 2)
        tx_id = tx.get("transaction_id", "")

        for order_code, expected_usd, chat_id, prod_type in pending_orders:
            if abs(amount_received - expected_usd) < 0.001:
                cur.execute(
                    "UPDATE invoices SET status = 'PAID', paid_at = datetime('now', 'localtime') WHERE order_code = ?",
                    (order_code,)
                )
                conn.commit()
                print(f"[TRC20 SUCCESS] Счёт {order_code} оплачен! Сумма: {amount_received} USDT, TXID: {tx_id[:12]}...")
                deliver_product(chat_id, prod_type, order_code)
                tg_send(5129658514, f"🔔 *АВТО-КАССА TRC20*: Ордер `{order_code}` оплачен на сумму `{amount_received}` USDT!\nTXID: `{tx_id}`")
                break

    conn.close()

print("[*] Демон TRC20 Watcher запущен. Мониторинг сети Tron активен...")
while True:
    check_incoming_transfers()
    time.sleep(45)
