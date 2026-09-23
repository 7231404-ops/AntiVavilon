import telebot
from telebot import types

TOKEN = "***REMOVED_A18_OLD_1***"
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['test'])
def test_cmd(msg):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Нажми меня (Тест)", callback_data="test_btn"))
    bot.send_message(msg.chat.id, "Тестовая панель:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def any_call(call):
    print(f"\n[+] КЛИК ПОЛУЧЕН: data={call.data}, user={call.from_user.id}")
    bot.answer_callback_query(call.id, text="Клик сработал!")
    bot.send_message(call.message.chat.id, f"✅ Сигнал получен! Callback: {call.data}")

print("[*] Тестовый слушатель запущен. Отправьте /test в бота...")
bot.infinity_polling()
