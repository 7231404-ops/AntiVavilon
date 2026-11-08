#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect("a18_docflow.db")
print("=== РЕЕСТР ПЛАТЕЖНЫХ ТРИГГЕРОВ A18 (KASPI LINKER) ===")
rows = conn.execute("SELECT invoice_num, counterparty, amount_kzt, status FROM invoices WHERE status='PENDING'").fetchall()
if not rows:
    print("[*] Активных счетов в статусе PENDING нет.")
else:
    for doc, party, amount, status in rows:
        print(f"[{status}] {doc} | {party} | {amount:,.2f} KZT -> https://kaspi.kz/pay/{doc}")
conn.close()
