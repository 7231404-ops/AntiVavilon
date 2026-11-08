#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import sqlite3
import subprocess
from datetime import datetime

DB_FILE = "a18_docflow.db"

def confirm_payment(invoice_num, amount_received, tx_id="INTERNAL_MANUAL", source="CSV_GATE"):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    # 1. Проверяем наличие инвойса и его параметры
    cur.execute("SELECT id, counterparty, amount_kzt, status FROM invoices WHERE invoice_num = ?", (invoice_num,))
    row = cur.fetchone()

    if not row:
        print(f"[-] ОШИБКА: Инвойс {invoice_num} не найден в реестре.")
        conn.close()
        sys.exit(1)

    inv_id, counterparty, amount_expected, current_status = row

    # 2. Проверка статуса (только PENDING)
    if current_status != "PENDING":
        print(f"[-] ОТКЛОНЕНО: Инвойс {invoice_num} имеет статус '{current_status}' (ожидался 'PENDING'). Защита от Replay-атаки.")
        conn.close()
        sys.exit(2)

    # 3. Проверка точного совпадения суммы
    if abs(float(amount_received) - float(amount_expected)) > 0.01:
        print(f"[-] РАСХОЖДЕНИЕ СУММЫ: Ожидалось {amount_expected:,.2f} KZT, получено {amount_received:,.2f} KZT. Платеж заблокирован.")
        cur.execute("""
            INSERT INTO payment_audit_log 
            (doc_number, amount_expected, amount_received, tx_id, source, verification_status, created_at)
            VALUES (?, ?, ?, ?, ?, 'REJECTED_AMOUNT_MISMATCH', ?)
        """, (invoice_num, amount_expected, amount_received, tx_id, source, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        sys.exit(3)

    # 4. Атомарное обновление статуса
    cur.execute("""
        UPDATE invoices 
        SET status = 'PAID' 
        WHERE invoice_num = ? AND status = 'PENDING' AND abs(amount_kzt - ?) <= 0.01
    """, (invoice_num, amount_expected))

    if cur.rowcount != 1:
        conn.rollback()
        print(f"[-] ТРАНЗАКЦИОННЫЙ СБОЙ: Изменено строк: {cur.rowcount}. Откат изменений.")
        conn.close()
        sys.exit(4)

    # 5. Запись в аудит-лог
    cur.execute("""
        INSERT INTO payment_audit_log 
        (doc_number, amount_expected, amount_received, tx_id, source, verification_status, created_at)
        VALUES (?, ?, ?, ?, ?, 'VERIFIED', ?)
    """, (invoice_num, amount_expected, amount_received, tx_id, source, datetime.now().isoformat()))

    conn.commit()
    conn.close()

    print(f"[+] ПЛАТЕЖ ВЕРИФИЦИРОВАН: {invoice_num} ({counterparty}) на сумму {amount_expected:,.2f} KZT [PAID]")
    print(f"[+] Фиксация в аудит-логе (TXID: {tx_id})")

    # 6. Запуск суверенного моста только после успешного коммита
    print("[*] Обновление суверенного реестра Буквицы...")
    subprocess.run(["python3", "bridge_vavilon_to_slavic.py"])

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование: python3 confirm_pay.py <DOC_NUMBER> <AMOUNT_KZT> [TX_ID] [SOURCE]")
        sys.exit(1)

    doc_num = sys.argv[1].strip()
    try:
        amt = float(sys.argv[2].strip())
    except ValueError:
        print("[-] Ошибка: сумма должна быть числом.")
        sys.exit(1)

    tx = sys.argv[3].strip() if len(sys.argv) > 3 else "TX-MANUAL-" + datetime.now().strftime("%Y%m%d%H%M%S")
    src = sys.argv[4].strip() if len(sys.argv) > 4 else "CLI"

    confirm_payment(doc_num, amt, tx, src)
