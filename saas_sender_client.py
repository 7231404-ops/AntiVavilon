import os
from db_client import get_db_connection

def register_lead(username, telegram_id):
    """Регистрирует нового лида в базе данных, предотвращая дублирование"""
    conn = get_db_connection()
    if not conn:
        return None
    try:
        cur = conn.cursor()
        # Проверяем, существует ли уже такой лид
        cur.execute("SELECT id FROM captured_leads WHERE telegram_id = %s;", (telegram_id,))
        row = cur.fetchone()
        if row:
            return row[0]  # Возвращаем существующий ID

        # Если лид новый — записываем
        query = """
            INSERT INTO captured_leads (username, telegram_id)
            VALUES (%s, %s)
            RETURNING id;
        """
        cur.execute(query, (username, telegram_id))
        new_id = cur.fetchone()[0]
        conn.commit()
        return new_id
    except Exception as e:
        print(f"[-] Ошибка при регистрации лида {username}: {e}")
        return None
    finally:
        conn.close()

def log_delivery(lead_id, status, error_msg=None):
    """Фиксирует результат отправки сообщения лиду"""
    conn = get_db_connection()
    if not conn:
        return False
    try:
        cur = conn.cursor()
        query = """
            INSERT INTO delivery_logs (lead_id, status)
            VALUES (%s, %s);
        """
        # Если статус содержит ошибку, мы можем расширить запись
        final_status = status if not error_msg else f"FAILED: {error_msg[:40]}"
        cur.execute(query, (lead_id, final_status))
        conn.commit()
        return True
    except Exception as e:
        print(f"[-] Ошибка записи лога доставки: {e}")
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    print("[*] Тест регистрации лида и лога доставки...")
    # Тестовый прогон на вымышленном лиде
    lead_id = register_lead("test_user_a18", 999888777)
    if lead_id:
        print(f"[+] Лид успешно зарегистрирован в БД с ID: {lead_id}")
        if log_delivery(lead_id, "SENT"):
            print("[+] Лог доставки успешно записан в БД!")
    else:
        print("[-] Тест провален.")
