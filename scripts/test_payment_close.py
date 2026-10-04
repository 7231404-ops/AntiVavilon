import sys
import os
import sqlite3

# Добавляем корень проекта в путь импорта
sys.path.append(os.path.expanduser("~/AntiVavilon"))
from a18_sovereign_agent import DB_PATH, log_dialog

client = "+77010000001"
payment_msg = "Оплатил 85 000 KZT на Kaspi, ловите чек. Когда приступаем?"

print(f"Клиент сообщает: {payment_msg}\n")

# Фиксируем подтверждение и закрытие оплаты в реестре
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
cur.execute("""
    UPDATE leads_registry 
    SET stage = 'paid', updated_at = CURRENT_TIMESTAMP 
    WHERE client_id = ?
""", (client,))
conn.commit()
conn.close()

reply = (
    "Оплата 85 000 KZT зафиксирована в реестре! Заказ передан инженерам контура ТЧ-20. "
    "Начинаем развертывание узла телеметрии и подготовку Executive Summary v5.6. "
    "Первый технический отчет будет предоставлен в этот чат согласно регламенту. Работаем!"
)

# Сохраняем финальную итерацию в историю диалогов
log_dialog("WhatsApp", client, "user", payment_msg)
log_dialog("WhatsApp", client, "assistant", reply)

print("Ответ AI-сотрудника:")
print(reply)
