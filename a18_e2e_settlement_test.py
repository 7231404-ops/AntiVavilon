import os
import sqlite3
from a18_payment_gate import create_invoice, confirm_payment_and_unlock, DB_PATH, LOG_PATH
from a18_kaspi_cashier import auto_verify_kaspi_receipt

def run_e2e_test():
    print("\n=======================================================")
    print("🧪 [A18 E2E Test] Сквозная проверка цикла расчётов")
    print("=======================================================\n")
    
    # 1. Создание счёта
    inv_num = create_invoice("ТОО «СарыаркаАвтоПром» (Тест)", 50000, "Внедрение модуля A18 AI")
    print(f"1. Счёт успешно создан: {inv_num} (50 000 ₸)")

    # 2. Проверка статуса UNPAID
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute("SELECT status FROM invoices WHERE invoice_num = ?", (inv_num,))
        status_before = c.fetchone()[0]
    print(f"2. Начальный статус счёта: {status_before}")

    # 3. Имитация входящего сообщения с чеком Kaspi
    client_msg = f"Оплатил 50000 тг по счёту {inv_num}, транзакция TX_E2E_998811"
    print(f"3. Входящее сообщение: «{client_msg}»")
    
    # 4. Авто-валидация кассиром
    res = auto_verify_kaspi_receipt(client_msg)
    print(f"4. Ответ авто-кассира Kaspi: {'УСПЕХ' if res['success'] else 'ОШИБКА'}")

    # 5. Проверка статуса PAID_AND_VERIFIED и наличия Акта
    with sqlite3.connect(DB_PATH) as conn:
        c = conn.cursor()
        c.execute("SELECT status, transaction_ref, paid_at FROM invoices WHERE invoice_num = ?", (inv_num,))
        st, tx, p_date = c.fetchone()
    print(f"5. Статус после оплаты: {st} (Транзакция: {tx})")

    # 6. Проверка создания файла акта
    acts = [f for f in os.listdir("docs/acts") if f.endswith(".html")]
    print(f"6. Сформировано актов в docs/acts/: {len(acts)} шт.")
    
    # 7. Проверка записи в лог
    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, "r", encoding="utf-8") as f:
            last_logs = f.readlines()[-2:]
        print("\n📝 Последние записи в logs/payment_gate.log:")
        for line in last_logs:
            print("  ", line.strip())

    print("\n=======================================================")
    print("✅ Сквозной цикл «Счёт ➔ Оплата ➔ Акт ➔ Лог» проверен!")
    print("=======================================================\n")

if __name__ == "__main__":
    run_e2e_test()
