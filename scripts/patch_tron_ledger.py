import re
import os

WATCHER_PATH = os.path.expanduser("~/AntiVavilon/tron_watcher.py")

ledger_func = '''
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
                    m = re.search(r'ORD-(\\d+)', last_line)
                    if m:
                        next_num = int(m.group(1)) + 1
        except Exception:
            pass
    order_id = f"ORD-{next_num:03d}"
    short_hash = f"SHA256:{tx_id[:8]}" if tx_id else f"SHA256:tron_{int(time.time())}"
    entry = f"| {timestamp} | {order_id} | 5,000 KZT | CONFIRMED | {short_hash} | TRON TRC20 |\\n"
    try:
        with open(ledger_file, "a", encoding="utf-8") as f:
            f.write(entry)
        print(f"[+] Реестр пополнен заказом: {order_id}")
    except Exception as e:
        print(f"[-] Ошибка записи в реестр: {e}")
'''

with open(WATCHER_PATH, "r", encoding="utf-8") as f:
    content = f.read()

if "append_to_ledger" not in content:
    content = content.replace("def deliver_product(", ledger_func + "\ndef deliver_product(")
    content = content.replace("def deliver_product(chat_id, prod_type, order_code):", "def deliver_product(chat_id, prod_type, order_code):\n    append_to_ledger(order_code)")
    with open(WATCHER_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    print("[+] Связка tron_watcher -> LEDGER_SNAPSHOT успешно внедрена!")
else:
    print("[!] Связка уже присутствует в tron_watcher.py.")
