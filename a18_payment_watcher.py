import os
import re
import json
import sqlite3
import urllib.request
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
from a18_payment_gate import confirm_payment_and_unlock, ensure_invoices_schema

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DB_PATH = os.path.join(BASE_DIR, "a18_docflow.db")
INBOX_DIR = os.path.join(BASE_DIR, "statement_inbox")
LOG_PATH = os.path.join(BASE_DIR, "logs/payment_watcher.log")
os.makedirs(INBOX_DIR, exist_ok=True)
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

logger = logging.getLogger("A18PaymentWatcher")
logger.setLevel(logging.INFO)
if not logger.handlers:
    rf_handler = RotatingFileHandler(LOG_PATH, maxBytes=1024*1024, backupCount=3, encoding="utf-8")
    rf_handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S"))
    logger.addHandler(rf_handler)

# Строго из окружения без дефолтных значений
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")

def parse_statement_file(file_path: str) -> list[dict]:
    """Парсинг выписки на предмет номеров счетов и сумм."""
    transactions = []
    if not os.path.exists(file_path):
        return transactions

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    # Поиск шаблона: номер счёта и сумма
    pattern = re.compile(r'(A18-INV-\d{6}-\d{4}).*?(\d[\d\s]*)(?:₸|KZT|тг|тенге)?', re.IGNORECASE)
    for match in pattern.finditer(content):
        inv_num = match.group(1).upper()
        raw_amt = match.group(2).replace(" ", "").strip()
        try:
            amount = int(raw_amt)
            transactions.append({"invoice_num": inv_num, "amount": amount, "raw_match": match.group(0)})
        except ValueError:
            continue

    return transactions

def process_incoming_statements():
    """Обработка файлов выписок с точной проверкой суммы."""
    if not os.path.exists(DB_PATH):
        return

    files = [os.path.join(INBOX_DIR, f) for f in os.listdir(INBOX_DIR) if os.path.isfile(os.path.join(INBOX_DIR, f))]
    
    for fpath in files:
        txs = parse_statement_file(fpath)
        for tx in txs:
            inv_num = tx["invoice_num"]
            amount = tx["amount"]

            with sqlite3.connect(DB_PATH) as conn:
                ensure_invoices_schema(conn)
                c = conn.cursor()
                c.execute("SELECT amount_kzt, status, counterparty FROM invoices WHERE invoice_num = ?", (inv_num,))
                row = c.fetchone()

                if not row:
                    continue

                expected_amt, status, client = row

                # Строгая проверка: сумма должна совпадать в точности (не меньше и не больше)
                if status == "UNPAID":
                    if amount is not None and amount == expected_amt:
                        tx_ref = f"AUTO_STATEMENT_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                        success = confirm_payment_and_unlock(inv_num, transaction_ref=tx_ref)
                        if success:
                            logger.info(f"✅ Авто-подтверждение: Счёт {inv_num} ({client}) на {amount:,} ₸ оплачен.")
                    else:
                        logger.warning(f"⚠️ Несовпадение суммы для {inv_num}: ожидалось {expected_amt}, получено {amount}")

        # Перенос обработанного файла в архив
        try:
            processed_dir = os.path.join(INBOX_DIR, "processed")
            os.makedirs(processed_dir, exist_ok=True)
            os.rename(fpath, os.path.join(processed_dir, os.path.basename(fpath)))
        except Exception as e:
            logger.error(f"Ошибка переноса файла {fpath}: {e}")

if __name__ == "__main__":
    process_incoming_statements()
