import telebot, sqlite3, os, subprocess, datetime, random
from telebot import types

# --- Конфигурация ---
BOT_TOKEN = os.getenv("***REMOVED_A18_OLD_1***")
if not BOT_TOKEN:
    # Fallback на старый файл, если переменная не задана
    TOKEN_PATH = os.path.expanduser('~/AntiVavilon/config/bot_token.txt')
    if os.path.exists(TOKEN_PATH):
        BOT_TOKEN = open(TOKEN_PATH).read().strip()
if not BOT_TOKEN:
    exit("❌ Токен бота не найден! Укажите BOT_TOKEN в .env или создайте config/bot_token.txt")

ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "1853566764")  # id админа (текущий по умолчанию)

bot = telebot.TeleBot(BOT_TOKEN)
VIP_CHANNEL_ID = "-1002485930129"

user_state = {}

def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn1 = types.KeyboardButton("🔋 Статус Устройства")
    btn2 = types.KeyboardButton("💰 Касса / Kaspi")
    btn3 = types.KeyboardButton("➕ Выдать VIP")
    btn4 = types.KeyboardButton("📊 Отчет")
    btn5 = types.KeyboardButton("🧹 Очистка RAM")
    btn6 = types.KeyboardButton("📦 Бэкап БД")
    markup.add(btn1, btn2, btn3, btn4, btn5, btn6)
    return markup

# ---------- Обработчики команд ----------

@bot.message_handler(commands=['start'])
def handle_start(message):
    args = message.text.split()
    if len(args) > 1:
        code = args[1].strip()
        db_path = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
        try:
            conn = sqlite3.connect(db_path)
            cur = conn.cursor()
            cur.execute("SELECT phone, exp FROM subs WHERE code = ?", (code,))
            sub = cur.fetchone()
            conn.close()

            if sub:
                phone, exp = sub
                invite = bot.create_chat_invite_link(
                    chat_id=VIP_CHANNEL_ID,
                    member_limit=1,
                    name=f"Sub: {phone}"
                )
                bot.send_message(
                    message.chat.id,
                    f"✅ *ДОСТУП АКТИВИРОВАН!*\n\n"
                    f"👤 Клиент: `{phone}`\n"
                    f"📅 Доступ до: `{exp}`\n\n"
                    f"🔗 Твоя личная ссылка в VIP-канал:\n{invite.invite_link}",
                    parse_mode="Markdown"
                )
            else:
                bot.send_message(message.chat.id, "❌ Неверный или использованный токен доступа.")
        except Exception as e:
            bot.send_message(message.chat.id, f"⚠️ Ошибка системы: {e}")
    else:
        bot.send_message(
            message.chat.id,
            "👋 **Система управления AntiVavilon / A18 готова к работе.**\nИспользуй кнопки меню ниже для управления:",
            reply_markup=get_main_keyboard(),
            parse_mode="Markdown"
        )

@bot.message_handler(commands=['confirm'])
def handle_manual_confirm(message):
    """Ручное подтверждение оплаты: /confirm <номер_счёта>"""
    # Проверка, что вызывающий - админ
    if str(message.chat.id) != ADMIN_CHAT_ID:
        bot.send_message(message.chat.id, "⛔️ Недостаточно прав.")
        return

    args = message.text.split()
    if len(args) < 2:
        bot.send_message(message.chat.id, "Используй: /confirm A18-INV-...")
        return

    invoice_num = args[1].strip().upper()

    from a18_payment_gate import confirm_payment_and_unlock
    success = confirm_payment_and_unlock(invoice_num)

    if success:
        bot.send_message(message.chat.id, f"✅ Счёт {invoice_num} подтверждён и закрыт. Акт сгенерирован.")
    else:
        bot.send_message(message.chat.id, f"❌ Не удалось подтвердить {invoice_num}. Проверь номер или статус.")

# ---------- Обработчики кнопок меню ----------

@bot.message_handler(func=lambda msg: msg.text == "🔋 Статус Устройства")
def handle_status(message):
    try:
        mem = subprocess.check_output("free -m", shell=True).decode('utf-8')
        ps_count = subprocess.check_output("ps aux | grep python3 | wc -l", shell=True).decode('utf-8').strip()
        res = (
            f"⚡ **СТАТУС СИСТЕМЫ TERMUX**\n\n"
            f"🐍 Активных Python-процессов: `{ps_count}`\n"
            f"💾 Оперативная память (MB):\n```\n{mem}\n```"
        )
        bot.send_message(message.chat.id, res, parse_mode="Markdown")
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Ошибка получения статуса: {e}")

@bot.message_handler(func=lambda msg: msg.text == "💰 Касса / Kaspi")
def handle_kassa(message):
    db_path = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("SELECT SUM(CAST(amount AS INTEGER)) FROM subs")
        total = cur.fetchone()[0] or 0
        cur.execute("SELECT COUNT(*) FROM subs")
        count = cur.fetchone()[0] or 0
        conn.close()

        bot.send_message(
            message.chat.id,
            f"💰 **КАССА & ТРАНЗАКЦИИ**\n\n"
            f"📈 Всего подписок: `{count}`\n"
            f"💵 Общая сумма кассы: `{total:,.2f} ₸`",
            parse_mode="Markdown"
        )
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Ошибка чтения БД: {e}")

@bot.message_handler(func=lambda msg: msg.text == "➕ Выдать VIP")
def handle_grant_vip(message):
    user_state[message.chat.id] = {'step': 'phone'}
    bot.send_message(message.chat.id, "📱 Введи **телефон** или **@username** клиента:", parse_mode="Markdown")

@bot.message_handler(func=lambda msg: msg.text == "📊 Отчет")
def handle_report(message):
    db_path = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        cur.execute("SELECT phone, amount, exp, code FROM subs WHERE code IS NOT NULL ORDER BY rowid DESC LIMIT 5")
        rows = cur.fetchall()
        conn.close()

        text = "📊 **ПОСЛЕДНИЕ 5 VIP-АКТИВАЦИЙ:**\n\n"
        for r in rows:
            text += f"👤 `{r[0]}` | 💰 `{r[1]} ₸` | 🔑 `{r[3]}`\n📅 До: `{r[2]}`\n---------------\n"

        bot.send_message(message.chat.id, text, parse_mode="Markdown")
    except Exception as e:
        bot.send_message(message.chat.id, f"⚠️ Ошибка формирования отчета: {e}")

@bot.message_handler(func=lambda msg: msg.text == "🧹 Очистка RAM")
def handle_clean_ram(message):
    bot.send_message(message.chat.id, "⚡ Очищаю память и перезапускаю службы...")
    subprocess.Popen("~/start_all.sh", shell=True)

@bot.message_handler(func=lambda msg: msg.text == "📦 Бэкап БД")
def handle_manual_backup(message):
    db_path = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
    if os.path.exists(db_path):
        with open(db_path, 'rb') as doc:
            bot.send_document(message.chat.id, doc, caption="📦 **Ручной бэкап базы данных**", parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, "❌ Файл базы данных не найден!")

# ---------- Диалог выдачи VIP ----------

@bot.message_handler(func=lambda msg: msg.chat.id in user_state)
def process_vip_dialog(message):
    state = user_state[message.chat.id]
    if state['step'] == 'phone':
        state['phone'] = message.text.strip()
        state['step'] = 'amount'
        bot.send_message(message.chat.id, "💰 Введи **сумму оплаты (₸)**:", parse_mode="Markdown")
    elif state['step'] == 'amount':
        phone = state['phone']
        amount = message.text.strip()
        del user_state[message.chat.id]

        vip_code = f"VIP_{random.randint(10000000, 99999999)}"
        link = f"https://t.me/A18_SYSTEMS_bot?start={vip_code}"
        exp = (datetime.date.today() + datetime.timedelta(days=30)).strftime('%Y-%m-%d')

        db = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
        conn = sqlite3.connect(db)
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS subs (phone TEXT, amount TEXT, link TEXT, exp TEXT, code TEXT)")
        cursor.execute("INSERT INTO subs (phone, amount, link, exp, code) VALUES (?, ?, ?, ?, ?)", (phone, amount, link, exp, vip_code))
        conn.commit()
        conn.close()

        bot.send_message(
            message.chat.id,
            f"✅ *VIP-АКТИВАЦИЯ СОЗДАНА!*\n\n"
            f"👤 Клиент: `{phone}`\n"
            f"💰 Оплата: `{amount} ₸`\n"
            f"🔑 Токен: `{vip_code}`\n\n"
            f"🔗 *Ссылка для клиента:*\n{link}",
            parse_mode="Markdown",
            reply_markup=get_main_keyboard()
        )

if __name__ == '__main__':
    bot.infinity_polling()
