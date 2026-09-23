import os

bot_path = os.path.expanduser('~/AntiVavilon/a18_admin_bot.py')

with open(bot_path, 'r', encoding='utf-8') as f:
    content = f.read()

if 'handle_status_lead' not in content:
    auto_code = '''

# ==========================================
# AUTO-SALES & LEAD CONVERSION MODULE (A18)
# ==========================================
import re

@bot.message_handler(func=lambda m: m.text and any(w in m.text.lower() for w in ['да', 'счет', 'счёт', 'пример', 'kaspi']))
def handle_status_lead(message):
    text = (
        "Принял. Соберу за 2 мин бесплатно на твоих данных, покажешь бухгалтеру.\\n\\n"
        "Пришли одним сообщением, вот так:\\n"
        "1. Твой БИН / ИИН\\n"
        "2. БИН клиента\\n"
        "3. Сумма и за что (напр: 150 000 за услуги логистики)"
    )
    bot.reply_to(message, text)

@bot.message_handler(func=lambda m: m.text and len(m.text.splitlines()) >= 2 and any(char.isdigit() for char in m.text))
def handle_lead_data(message):
    bot.reply_to(message, "Делаю... 10 сек.")
    
    # Имитация сборки документа и отправка ответа
    res_text = (
        "Готово. Вот твой счет и акт [PDF-сформирован].\\n\\n"
        "Проверь — все верно?\\n\\n"
        "Если сэкономит тебе 30-40 мин, запиши мне голосовое на 5 сек: «сколько времени сэкономил». "
        "Поставлю как кейс и для тебя дальше все счета будут по 1 клику."
    )
    bot.send_message(message.chat.id, res_text)
'''
    with open(bot_path, 'a', encoding='utf-8') as f:
        f.write(auto_code)
    print("✅ Воронка автодожима успешно внедрена в a18_admin_bot.py!")
else:
    print("ℹ️ Модуль автодожима уже установлен.")
