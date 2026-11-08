#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import sqlite3
from datetime import datetime

DOCFLOW_DB = "a18_docflow.db"

def confirm_lead_to_invoice(lead_id: int, amount: float = 85000.0):
    with sqlite3.connect(DOCFLOW_DB) as conn:
        cursor = conn.cursor()
        
        # Получаем данные лида
        cursor.execute("SELECT company, contact, bottleneck, status FROM web_leads WHERE id = ?", (lead_id,))
        row = cursor.fetchone()
        
        if not row:
            print(f"[!] Ошибка: Лид #{lead_id} не найден в web_leads.")
            return

        company, contact, bottleneck, status = row
        
        if status == 'CONFIRMED':
            print(f"[!] Внимание: Лид #{lead_id} ({company}) уже подтвержден ранее.")
            return

        invoice_num = f"INV-{datetime.now().strftime('%Y%m%d')}-L{lead_id:03d}"
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # 1. Выставляем официальный инвойс в реестр
        cursor.execute("""
            INSERT INTO invoices (invoice_num, counterparty, amount_kzt, status, created_at)
            VALUES (?, ?, ?, 'PENDING', ?)
        """, (invoice_num, company, amount, now_str))

        # 2. Обновляем статус лида
        cursor.execute("UPDATE web_leads SET status = 'CONFIRMED' WHERE id = ?", (lead_id,))
        conn.commit()

        print(f"[+] ЛИД #{lead_id} ({company}) УСПЕШНО ПОДТВЕРЖДЕН.")
        print(f"[+] Выставлен официальный инвойс: {invoice_num} на {amount:,.0f} KZT [PENDING]")
        print(f"[+] Основание: Договор/Оферта акцептована.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python3 confirm_lead.py <lead_id> [сумма_KZT]")
        sys.exit(1)
        
    l_id = int(sys.argv[1])
    amt = float(sys.argv[2]) if len(sys.argv) > 2 else 85000.0
    confirm_lead_to_invoice(l_id, amt)
