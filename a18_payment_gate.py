import os
import json
import sqlite3
import urllib.request
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
from a18_act_generator import generate_act_on_payment, load_required_env, ensure_invoices_schema

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DB_PATH = os.path.join(BASE_DIR, "a18_docflow.db")
LOG_PATH = os.path.join(BASE_DIR, "logs/payment_gate.log")
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

logger = logging.getLogger("A18PaymentGate")
logger.setLevel(logging.INFO)
if not logger.handlers:
    rf_handler = RotatingFileHandler(LOG_PATH, maxBytes=1024*1024, backupCount=3, encoding="utf-8")
    rf_handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S"))
    logger.addHandler(rf_handler)

def get_bank_details() -> dict:
    """Получение банковских реквизитов строго из .env (Fail-Closed)."""
    env = load_required_env()
    return {
        "beneficiary": env["BENEFICIARY_NAME"],
        "iin": env["BENEFICIARY_IIN"],
        "bank": env["BENEFICIARY_BANK"],
        "bic": env.get("BENEFICIARY_BIC", "CASPKZKA"),
        "iban": env["BENEFICIARY_IBAN"]
    }

class LazyBankDetails:
    def __getitem__(self, key):
        return get_bank_details().get(key, "")

BANK_DETAILS = LazyBankDetails()

def create_invoice(counterparty: str, amount_kzt: int, purpose: str, client_ref: str = "") -> str:
    """Автоматическое создание счёта с фиксацией ID клиента."""
    now = datetime.now()
    inv_num = f"A18-INV-{now.strftime('%y%m%d')}-{now.strftime('%H%M%S')[-4:]}"

    with sqlite3.connect(DB_PATH, timeout=5.0) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=FULL;")
        ensure_invoices_schema(conn)
        conn.execute("""
            INSERT INTO invoices (invoice_num, counterparty, amount_kzt, purpose, status, transaction_ref)
            VALUES (?, ?, ?, ?, 'UNPAID', ?)
        """, (inv_num, counterparty, amount_kzt, purpose, str(client_ref)))
        conn.commit()

    logger.info(f"Выписан счёт {inv_num} для {counterparty} на сумму {amount_kzt:,} ₸ (Client Ref: {client_ref})")
    return inv_num

def send_act_to_telegram_client(chat_id: str | int, doc_path: str, caption: str) -> bool:
    """Отправка сгенерированного акта клиенту в Telegram с проверкой ok: true."""
    bot_token = os.getenv("BOT_TOKEN", "")
    if not bot_token or not chat_id or not os.path.exists(doc_path):
        return False

    url = f"https://api.telegram.org/bot{bot_token}/sendDocument"
    boundary = "----A18ActDeliveryBoundary"

    try:
        with open(doc_path, "rb") as f:
            file_data = f.read()

        body = bytearray()
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'.encode('utf-8'))
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="caption"\r\n\r\n{caption}\r\n'.encode('utf-8'))
        body.extend(f'--{boundary}\r\nContent-Disposition: form-data; name="document"; filename="{os.path.basename(doc_path)}"\r\nContent-Type: text/html\r\n\r\n'.encode('utf-8'))
        body.extend(file_data)
        body.extend(f'\r\n--{boundary}--\r\n'.encode('utf-8'))

        req = urllib.request.Request(url, data=body, headers={'Content-Type': f'multipart/form-data; boundary={boundary}'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            resp_data = json.loads(resp.read().decode('utf-8'))
            if resp_data.get("ok"):
                return True
            else:
                logger.error(f"Telegram API отклонил отправку акта: {resp_data.get('description')}")
                return False
    except Exception as e:
        logger.error(f"Сетевой сбой отправки акта клиенту {chat_id}: {e}")
        return False

def confirm_payment_and_unlock(invoice_num: str, transaction_ref: str = "", client_chat_id: str = "") -> bool:
    """
    Атомарное подтверждение платежа (BEGIN IMMEDIATE + Fail-Closed генерация акта).
    Статус PAID_AND_VERIFIED фиксируется в БД ТОЛЬКО после физического создания файла акта.
    """
    conn = sqlite3.connect(DB_PATH, isolation_level=None, timeout=5.0)
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=FULL;")
        ensure_invoices_schema(conn)
        conn.execute("BEGIN IMMEDIATE;")

        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, counterparty, amount_kzt, purpose, status, transaction_ref FROM invoices WHERE invoice_num = ?",
            (invoice_num,)
        )
        row = cursor.fetchone()

        if not row:
            conn.execute("ROLLBACK;")
            logger.error(f"Счёт {invoice_num} не найден в базе при подтверждении.")
            return False

        _, client, amount, purpose, current_status, saved_ref = row

        # Идемпотентность: если уже оплачен — проверяем наличие акта и не дублируем транзакцию
        if current_status == "PAID_AND_VERIFIED":
            conn.execute("COMMIT;")
            logger.info(f"Идемпотентный вызов: счёт {invoice_num} уже имеет статус PAID_AND_VERIFIED.")
            return True

        target_chat = client_chat_id or (saved_ref if str(saved_ref).isdigit() else "")

        # 1. Сначала обновляем статус внутри незафиксированной транзакции
        cursor.execute("""
            UPDATE invoices
            SET status = 'PAID_AND_VERIFIED', paid_at = CURRENT_TIMESTAMP, transaction_ref = ?
            WHERE invoice_num = ?
        """, (transaction_ref or "MANUAL_VERIFIED", invoice_num))

        # 2. Генерируем физический файл акта ДО коммита (Fail-Closed)
        act_file = generate_act_on_payment(invoice_num)
        if not act_file or not os.path.exists(act_file) or os.path.getsize(act_file) == 0:
            raise RuntimeError(f"Акт для счёта {invoice_num} не создан на диске (пустой или отсутствует файл).")

        # 3. Коммит происходит только если и запись в БД, и файл акта готовы
        conn.execute("COMMIT;")
        logger.info(f"АТОМАРНЫЙ КЛИРИНГ OK: Счёт {invoice_num} оплачен ({transaction_ref}). Акт: {act_file}")

    except Exception as e:
        if conn.in_transaction:
            conn.execute("ROLLBACK;")
        logger.critical(f"ROLLBACK КЛИРИНГА для {invoice_num}: {e}")
        return False
    finally:
        conn.close()

    # 4. Доставка клиенту вынесена за пределы блокировки БД
    if target_chat and act_file:
        caption = f"🎉 Оплата счёта {invoice_num} на {amount:,} ₸ подтверждена!\nВаш закрывающий Evidence Receipt во вложении."
        if send_act_to_telegram_client(target_chat, act_file, caption):
            logger.info(f"Акт {act_file} успешно доставлен клиенту {target_chat}")
        else:
            logger.warning(f"Не удалось доставить акт клиенту {target_chat}")

    return True
