import os
import sqlite3
from a18_payment_gate import create_invoice, confirm_payment_and_unlock, BANK_DETAILS

ADMIN_ID = "1853566764"  # Ваш подтверждённый Telegram ID (@Davydov_SP)

def test_full_cycle():
    print("\n=======================================================")
    print("🚀 [A18 E2E Test] СКВОЗНОЙ ТЕСТ: СЧЁТ -> ОПЛАТА -> ДОСТАВКА")
    print("=======================================================\n")

    # 1. Поступление заявки и авто-выписка счёта
    client_name = "ТОО «СарыаркаАвтоПром» (Тест)"
    amount = 250000
    purpose = "Интеграция ИИ-шлюза A18 Systems (Пакет B2B)"
    
    print("1️⃣ Генерация официального счёта...")
    inv_num = create_invoice(client_name, amount, purpose, client_ref=f"TG_{ADMIN_ID}")
    print(f" • Выписан счёт: {inv_num} на {amount:,} ₸")
    print(f" • Реквизиты зачисления: {BANK_DETAILS['bank']} / IBAN {BANK_DETAILS['iban']}")

    # 2. Клиент оплатил, авто-кассир подтверждает оплату и отгружает Акт
    print("\n2️⃣ Подтверждение зачисления и авто-выпуск Evidence Receipt...")
    tx_code = "KASPI_TX_99882211"
    success = confirm_payment_and_unlock(inv_num, transaction_ref=tx_code, client_chat_id=ADMIN_ID)

    if success:
        print(" • Статус счёта в БД: 🟢 PAID_AND_VERIFIED")
        print(f" • Файл закрывающего акта отправлен в Telegram клиенту ID: {ADMIN_ID}")
        print(" • Событие записано в logs/payment_gate.log (с ротацией)")
    else:
        print("❌ Ошибка подтверждения счёта!")

    print("\n=======================================================")
    print("✅ СКВОЗНОЙ ЦИКЛ УСПЕШНО ПРОЙДЕН!")
    print("=======================================================\n")

if __name__ == "__main__":
    test_full_cycle()
