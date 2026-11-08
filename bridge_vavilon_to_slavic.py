#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
МОСТ: Вавилон -> Славянский Суверенный Контур
Синхронизирует счета из a18_docflow.db с матрицей Буквицы и реестром slavic_sovereign.db.
"""

import sqlite3
import os
import sys
import json
from slavic_engine import SlavicArithmetic, SlavicLedgerNode

DOCFLOW_DB = "a18_docflow.db"

def init_docflow_mock_if_needed():
    """Проверка наличия базы документооборота. При отсутствии - создание эталона."""
    with sqlite3.connect(DOCFLOW_DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_num TEXT UNIQUE NOT NULL,
                counterparty TEXT NOT NULL,
                amount_kzt REAL NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        # Если записей нет, вносим контрольную сделку
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM invoices")
        if cursor.fetchone()[0] == 0:
            conn.execute("""
                INSERT INTO invoices (invoice_num, counterparty, amount_kzt, status, created_at)
                VALUES ('INV-2026-001', 'ТОО Контакт-Север', 85000.0, 'PAID', '2026-09-25 05:00:00')
            """)
            conn.execute("""
                INSERT INTO invoices (invoice_num, counterparty, amount_kzt, status, created_at)
                VALUES ('INV-2026-002', 'ИП Вектор-Юг', 120000.0, 'PENDING', '2026-09-25 05:30:00')
            """)
            conn.commit()

def run_bridge():
    print("[*] Сканирование первичного контура a18_docflow.db...")
    init_docflow_mock_if_needed()
    
    slavic_node = SlavicLedgerNode()
    
    with sqlite3.connect(DOCFLOW_DB) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT invoice_num, counterparty, amount_kzt, status FROM invoices")
        rows = cursor.fetchall()

    total_sovereign_kzt = 0.0
    processed = []

    for doc_num, party, amount, status in rows:
        # Проверяем статус в Вавилоне
        is_paid = (status.upper() == "PAID")
        
        # Переводим в славянскую меру (сотни KZT)
        base_merit = int(amount // 100) if amount > 0 else 1
        bukva = SlavicArithmetic.to_bukvitsa(base_merit)
        
        # Прошиваем операцию через алгоритм 0+0=1
        meaning = f"Счет {doc_num} [{party}] - Статус: {status}"
        entry = slavic_node.manifest_resource(meaning=meaning, kzt_amount=amount)
        
        if is_paid:
            total_sovereign_kzt += amount

        processed.append({
            "документ": doc_num,
            "контрагент": party,
            "сумма_kzt": amount,
            "буквица": bukva,
            "мера_сотен": base_merit,
            "статус": status,
            "печать": entry["печать_правды"]
        })

    # Славянская мера общего суверенного капитала
    total_merit = int(total_sovereign_kzt // 100)
    total_bukva = SlavicArithmetic.to_bukvitsa(total_merit)

    print("\n=== ВЕДОМОСТЬ СУВЕРЕННОГО МОСТА ===")
    for p in processed:
        print(f"• {p['документ']} | {p['контрагент']} | {p['сумма_kzt']:,.0f} KZT -> Образ: {p['буквица']} ({p['мера_сотен']} мер) [{p['статус']}]")
    
    print("\n--------------------------------------------------")
    print(f"[+] Всего переведено в суверенитет: {total_sovereign_kzt:,.0f} KZT")
    print(f"[+] Общая мера капитала в Буквице: {total_bukva} (сотенных мер: {total_merit})")
    print(f"[+] Реестр зафиксирован в slavic_sovereign.db без участия Вавилона.")

if __name__ == "__main__":
    run_bridge()
