import re
import os
import sqlite3
from datetime import datetime
from a18_payment_gate import create_invoice, BANK_DETAILS

DB_PATH = "a18_docflow.db"

def process_whatsapp_message(sender_phone: str, user_text: str) -> str:
    """Обработчик входящих сообщений из WhatsApp."""
    text_lower = user_text.lower().strip()
    
    # 1. Запрос на оплату / покупку
    if any(w in text_lower for w in ["купить", "оплатить", "счет", "цена", "заказ", "стоимость"]):
        inv_num = create_invoice(f"WhatsApp Лид ({sender_phone})", 25000, "Услуги A18 Systems / Заказ")
        reply = (
            f"Здравствуйте! Спасибо за обращение. 🤝\n\n"
            f"🧾 Для вас сформирован официальный счёт № *{inv_num}*\n"
            f"• Сумма к оплате: 25 000 ₸\n"
            f"• Получатель: {BANK_DETAILS['beneficiary']}\n"
            f"• Банк: {BANK_DETAILS['bank']}\n"
            f"• Kaspi IBAN: `{BANK_DETAILS['iban']}`\n\n"
            f"После перевода отправьте квитанцию в этот чат — система автоматически подтвердит оплату!"
        )
        return reply

    # 2. Общая консультация и приветствие
    reply = (
        f"Здравствуйте! Вас приветствует умный ассистент A18 Systems. 🤖\n"
        f"Мы автоматизируем обработку заявок, ведем документооборот и круглосуточное вещание Радио-102.\n\n"
        f"Чем могу вам помочь?\n"
        f"1. Узнать прайс-лист и тарифы\n"
        f"2. Оформить заявку на подключение\n"
        f"3. Получить счет на оплату"
    )
    return reply

if __name__ == "__main__":
    print("\n--- ТЕСТ: Входящее сообщение в WhatsApp ---")
    incoming_phone = "+77771234567"
    incoming_text = "Здравствуйте, хочу заказать подключение рекламы на месяц, как оплатить?"
    
    answer = process_whatsapp_message(incoming_phone, incoming_text)
    print(f"📥 Клиент ({incoming_phone}): «{incoming_text}»\n")
    print(f"🤖 Ответ ИИ-Продавца:\n{answer}\n")
