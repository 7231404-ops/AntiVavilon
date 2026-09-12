import re
import re
import os

bot_file = os.path.expanduser('~/AntiVavilon/bot_farm_engine.py')

with open(bot_file, 'r', encoding='utf-8') as f:
    code = f.read()

# Проверяем и добавляем import sqlite3 в начало файла
if "import sqlite3" not in code:
    code = "import sqlite3\n" + code

vip_logic = '''
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if args and args[0].startswith("VIP_"):
        token = args[0]
        conn = sqlite3.connect(os.path.expanduser('~/AntiVavilon/data/finance.db'))
        cursor = conn.cursor()
        cursor.execute("SELECT client, amount, activated FROM vip_tokens WHERE token=?", (token,))
        row = cursor.fetchone()
        
        if row:
            client, amount, activated = row
            if not activated:
                cursor.execute("UPDATE vip_tokens SET activated=1 WHERE token=?", (token,))
                conn.commit()
                conn.close()
                await update.message.reply_text(
                    f"🎉 <b>VIP-ДОСТУП АКТИВИРОВАН!</b>\\n\\n"
                    f"👤 Клиент: <b>{client}</b>\\n"
                    f"💰 Сумма: <b>{amount:,.2f} ₸</b>\\n\\n"
                    f"Вам открыт полный доступ к модулям автоматизации A18 Core.",
                    parse_mode="HTML"
                )
                return
            else:
                conn.close()
                await update.message.reply_text("⚠️ <b>Этот VIP-токен уже был активирован ранее.</b>", parse_mode="HTML")
                return
        conn.close()

    markup = ReplyKeyboardMarkup(MAIN_KEYBOARD, resize_keyboard=True)
    await update.message.reply_text("<b>A18 CORE // Пушка A19 (Дожим) + A21 (Дашборд) АКТИВНЫ!</b>", parse_mode="HTML", reply_markup=markup)
'''

code = re.sub(r'async def start_cmd\(update: Update, context: ContextTypes\.DEFAULT_TYPE\):.*?(?=async def pipeline_cmd)', vip_logic + '\n\n', code, flags=re.DOTALL)

with open(bot_file, 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ Бот обновлен: импорт sqlite3 добавлен.")
