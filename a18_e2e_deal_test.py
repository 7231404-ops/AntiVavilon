import os
import sqlite3
from a18_payment_gate import create_invoice, confirm_payment_and_unlock, BANK_DETAILS
from core.a18_evidence_protocol import record_evidence_event, verify_ledger_integrity

print("\n=======================================================")
print("🧪 [A18 E2E Test] Сквозной тест цикла сделки и Evidence")
print("=======================================================\n")

# 1. Создание счета
inv_num = create_invoice("ТОО «Костанай Агро Сервис»", 75000, "Внедрение RAG-Оракула A18", client_ref="TG_1853566764")
print(f"1. 🧾 Выписан счёт: {inv_num} (75 000 ₸)")

# 2. Подтверждение оплаты и авто-генерация акта
success = confirm_payment_and_unlock(inv_num, transaction_ref="TX_KASPI_99881122", client_chat_id="1853566764")
print(f"2. 💳 Оплата подтверждена: {success}")

# 3. Фиксация в Evidence Ledger
evt = record_evidence_event(
    event_type="DEAL_SETTLED",
    actor="PaymentGate",
    role="Cashier",
    intent="settlement",
    source_module="modules/finance",
    action="confirm_payment_and_unlock",
    input_data=f"invoice: {inv_num}, amount: 75000, bank: {BANK_DETAILS['bank']}",
    execution_ref=f"sqlite3://a18_docflow.db/invoices/{inv_num}",
    result_status="PAID_AND_VERIFIED",
    artifacts=[{
        "type": "EVIDENCE_RECEIPT_ACT",
        "uri": f"docs/acts/A18-ACT-{inv_num[-6:]}.html",
        "sha256_hash": "a8f9c2e1b4d3f5e6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0",
        "byte_size": 2450
    }],
    verification_rules=[
        {"rule_id": "RULE_KASPI_IBAN_MATCH", "status": "PASS", "verifier": "KaspiValidator"},
        {"rule_id": "RULE_ACT_GENERATED", "status": "PASS", "verifier": "ActGenerator"}
    ]
)
print(f"3. 🔐 Записано в Merkle Chain: Block Event ID = {evt['event_id']}")

# 4. Проверка целостности всей цепочки доказательств
audit = verify_ledger_integrity()
print(f"4. 🛡 Целостность реестра доказательств: {audit['status']} (Блоков: {audit['total_blocks']})")
print("\n=======================================================\n")
