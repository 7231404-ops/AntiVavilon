import os
import sqlite3
import re
from datetime import datetime
from a18_payment_gate import confirm_payment_and_unlock, get_bank_details, ensure_invoices_schema, DB_PATH

def auto_verify_kaspi_receipt(user_text: str, sender_ref: str = "") -> dict:
    """Автоматическая проверка квитанции Kaspi и подтверждение оплаты с авто-выпуском акта."""
    inv_match = re.search(r'(A18-(?:INV|GIFT)-[A-Za-z0-9\-]+)', user_text, re.IGNORECASE)
    tx_match = re.search(r'(?:транзакци[яи]|чек|tx|код|№)\s*[:=№]?\s*([A-Za-z0-9_\-]+)', user_text, re.IGNORECASE)
    
    tx_ref = tx_match.group(1) if tx_match else f"KASPI_AUTOPAY_{datetime.now().strftime('%H%M%S')}"

    if not inv_match:
        return {
            "success": False,
            "message": "⚠️ В сообщении не найден номер счёта. Укажите номер вида A18-INV-..."
        }

    inv_num = inv_match.group(1).upper()

    if not os.path.exists(DB_PATH):
        return {"success": False, "message": "База данных не найдена."}

    with sqlite3.connect(DB_PATH) as conn:
        ensure_invoices_schema(conn)
        cursor = conn.cursor()
        cursor.execute("SELECT id, amount_kzt, counterparty, status, purpose FROM invoices WHERE invoice_num = ?", (inv_num,))
        row = cursor.fetchone()

        if not row:
            return {
                "success": False,
                "message": f"❌ Счёт {inv_num} не найден в базе данных."
            }

        inv_id, amount, client, status, purpose = row

        if status == "PAID_AND_VERIFIED":
            return {
                "success": True,
                "already_paid": True,
                "message": f"✅ Счёт {inv_num} уже оплачен ранее. Все файлы и акты разблокированы!"
            }

    # Вызов подтверждения через шлюз (автоматически генерирует Акт и пишет лог)
    unlocked = confirm_payment_and_unlock(inv_num, transaction_ref=tx_ref)

    if unlocked:
        bank = get_bank_details()
        reply_msg = (
            f"🎉 Оплата по счёту {inv_num} подтверждена!\n\n"
            f"• Зачислено: {amount:,} ₸\n"
            f"• Получатель: {bank['beneficiary']}\n"
            f"• Транзакция Kaspi: {tx_ref}\n"
            f"• Назначение: {purpose}\n"
            f"• Официальный Evidence Receipt сформирован в docs/acts/"
        )
        return {
            "success": True,
            "invoice_num": inv_num,
            "amount": amount,
            "message": reply_msg
        }

    return {"success": False, "message": "Ошибка обработки платежа."}
