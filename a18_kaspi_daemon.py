import os
import sqlite3
import time
from datetime import datetime
from a18_payment_gate import confirm_payment_and_unlock, DB_PATH, logger

def run_cashier_cycle():
    """Фоновый поиск транзакций, авто-подтверждение и отправка актов."""
    if not os.path.exists(DB_PATH):
        return

    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        # Ищем счета, где клиент указал номер чека, но статус еще UNPAID
        c.execute("""
            SELECT invoice_num, transaction_ref, counterparty, amount_kzt 
            FROM invoices 
            WHERE status = 'UNPAID' AND transaction_ref IS NOT NULL AND transaction_ref != ''
        """)
        pending = c.fetchall()

    for inv, tx, client, amount in pending:
        logger.info(f"Обнаружена транзакция Kaspi: {tx} для счёта {inv} ({amount:,} ₸)")
        # Авто-разблокировка и генерация акта
        confirm_payment_and_unlock(inv, transaction_ref=tx)

if __name__ == "__main__":
    run_cashier_cycle()
