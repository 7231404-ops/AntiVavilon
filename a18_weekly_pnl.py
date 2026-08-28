import os
import sqlite3
import json
from datetime import datetime
from a18_payment_gate import BANK_DETAILS

DB_PATH = os.path.expanduser("~/AntiVavilon/a18_docflow.db")

def generate_weekly_pnl():
    now = datetime.now()
    now_str = now.strftime("%d.%m.%Y %H:%M")
    
    total_invoiced = 0
    total_paid = 0
    invoices_count = 0
    paid_count = 0
    
    if os.path.exists(DB_PATH):
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT amount_kzt, status FROM invoices")
            for amount, status in cursor.fetchall():
                invoices_count += 1
                total_invoiced += amount
                if status == "PAID_AND_VERIFIED":
                    paid_count += 1
                    total_paid += amount

    pnl_data = {
        "timestamp": now_str,
        "beneficiary": BANK_DETAILS["beneficiary"],
        "iban": BANK_DETAILS["iban"],
        "invoices_total": invoices_count,
        "invoices_amount_kzt": total_invoiced,
        "paid_total": paid_count,
        "paid_amount_kzt": total_paid,
        "pending_amount_kzt": total_invoiced - total_paid,
        "depot_mustang_reserve_liters": 85000,
        "depot_mustang_valuation_kzt": 85000 * 240,
        "active_broadcast_tracks": 50
    }

    report_path = os.path.expanduser("~/AntiVavilon/data/pnl_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(pnl_data, f, ensure_ascii=False, indent=2)

    print("\n=======================================================")
    print(f"📊 A18 SYSTEMS — ЕЖЕНЕДЕЛЬНЫЙ ФИНАНСОВЫЙ ОТЧЁТ (P&L)")
    print(f"📅 Дата: {now_str}")
    print("=======================================================\n")
    print(f"• Всего выставлено счетов: {invoices_count} на сумму {total_invoiced:,} ₸")
    print(f"• Оплачено и подтверждено: {paid_count} на сумму {total_paid:,} ₸")
    print(f"• В ожидании оплаты: {pnl_data['pending_amount_kzt']:,} ₸")
    print(f"• Капитализация топлива Mustang Депо: {pnl_data['depot_mustang_valuation_kzt']:,} ₸ (85 000 л)")
    print(f"• Реквизиты зачисления: Kaspi IBAN {BANK_DETAILS['iban']}")
    print(f"\n✅ Отчёт P&L сохранён в: {report_path}\n")

if __name__ == "__main__":
    generate_weekly_pnl()
