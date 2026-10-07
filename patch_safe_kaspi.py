#!/usr/bin/env python3
from pathlib import Path

target = Path("/data/data/com.termux/files/home/AntiVavilon/commercial/gateway/bot_showcase.py")
code = target.read_text(encoding="utf-8")

# 1. Замена радио-оффера
old_radio_marker = 'if data == "offer_radio":'
old_node_marker = 'if data == "offer_node":'
old_matrix_marker = 'if data == "offer_matrix":'

if old_radio_marker in code and old_node_marker in code:
    # Вырезаем старый блок между радио и матрицей
    idx_radio = code.find(old_radio_marker)
    idx_matrix = code.find(old_matrix_marker)

    new_safe_block = '''if data == "offer_radio":
            txt = (
                "📻 <b>ИНФОРМАЦИОННЫЙ СЛОТ: РАДИО-102 (432 Гц)</b>\\n\\n"
                "• Аудио-джингл / оповещение (до 15 сек)\\n"
                "• Выход каждые 4 трека круглосуточно\\n"
                "• Взнос: <b>15 000 KZT / месяц</b>\\n\\n"
                "💳 Оплата Kaspi: <code>87785604142</code>\\n"
                "⚠️ <b>Правило безопасности:</b> оставьте поле комментария пустым или укажите <code>Инфо-услуги</code>\\n\\n"
                "<i>*Оплата подтверждает принятие условий публичной оферты.</i>"
            )
            markup = {"inline_keyboard": [
                [{"text": "💳 Оплатить 15 000 KZT (Kaspi)", "url": f"https://kaspi.kz/pay/{CONFIG.kaspi_phone}?amount=15000"}],
                [{"text": "📜 Публичная оферта и статус", "callback_data": "show_legal_terms"}],
                [{"text": "⬅️️ Назад в меню", "callback_data": "show_main_menu"}]
            ]}
            send_message(chat_id, txt, reply_markup=markup)
            return

        if data == "offer_node":
            txt = (
                "⚡ <b>РАЗВЁРТЫВАНИЕ АВТОНОМНОГО УЗЛА TCH-20</b>\\n\\n"
                "• Локальный стриминг 432 Гц + Казна + Витрина\\n"
                "• Автономный контур Termux без внешних серверов\\n"
                "• Инженерная сборка под ключ: <b>50 000 KZT</b>\\n\\n"
                "💳 Оплата Kaspi: <code>87785604142</code>\\n"
                "⚠️️ <b>Правило безопасности:</b> оставьте поле комментария пустым или укажите <code>Инженерные услуги</code>\\n\\n"
                "<i>*Оплата подтверждает принятие условий публичной оферты.</i>"
            )
            markup = {"inline_keyboard": [
                [{"text": "💳 Оплатить 50 000 KZT (Kaspi)", "url": f"https://kaspi.kz/pay/{CONFIG.kaspi_phone}?amount=50000"}],
                [{"text": "📜 Публичная оферта и статус", "callback_data": "show_legal_terms"}],
                [{"text": "⬅️ Назад в меню", "callback_data": "show_main_menu"}]
            ]}
            send_message(chat_id, txt, reply_markup=markup)
            return

        if data == "show_legal_terms":
            terms_txt = (
                "⚖️ <b>ЮРИДИЧЕСКИЙ РЕГЛАМЕНТ И ПУБЛИЧНАЯ ОФЕРТА</b>\\n\\n"
                "1. <b>Статус:</b> Предоставление консультационных, инженерных услуг и цифровых артефактов (матричные расчёты, конфигурации Termux).\\n"
                "2. <b>Эфир:</b> Сообщения Радио-102 носят статус частного информационного обмена в закрытой автономной сети.\\n"
                "3. <b>Взаиморасчёты:</b> Приём средств осуществляется в тенге (KZT) согласно ст. 395 ГК РК. Услуга считается оказанной в момент предоставления доступа/файла.\\n"
                "4. <b>Приватность:</b> Узел не передаёт персональные данные третьим лицам."
            )
            markup = {"inline_keyboard": [
                [{"text": "⬅️ Назад к тарифам", "callback_data": "show_main_menu"}]
            ]}
            send_message(chat_id, terms_txt, reply_markup=markup)
            return

        '''

    updated_code = code[:idx_radio] + new_safe_block + code[idx_matrix:]
    target.write_text(updated_code, encoding="utf-8")
    print("✅ ПАТЧ УСПЕШНО ПРИМЕНЁН: Kaspi-шлюз и оферта защищены.")
else:
    print("❌ Маркеры не найдены в файле.")
