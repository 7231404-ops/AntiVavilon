import re
#!/usr/bin/env python3
import os
import subprocess
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Настройка логов
logging.basicConfig(level=logging.INFO)

# НОВЫЙ ВАЛИДНЫЙ ТОКЕН
BOT_TOKEN = "YOUR_TOKEN_HERE"

COMMANDS = {
    "auto_lead": ("🤖 Авто-поиск клиентов (Лиды)", "RUN:~/AntiVavilon/a18_auto_lead_bot.py"),
    "client_offer": ("🚀 Сгенерировать оффер клиенту", "RUN:~/AntiVavilon/a18_client_offer_pack.py"),
    "auth_qr": ("🔐 Выдать QR-токен доступа", "RUN:~/AntiVavilon/a18_auth_qr_gate.py"),
    "make_act": ("📄 Сформировать Акт списания", "RUN:~/AntiVavilon/a18_auto_act_engine.py"),
    "stock_matrix": ("📦 Матрица остатков ГСМ", "RUN:~/AntiVavilon/a18_stock_matrix.py"),
    "gsm_report": ("📋 Утренний рапорт ГСМ", "RUN:~/AntiVavilon/a18_daily_gsm_report.py"),
    "make_quote": ("💼 Сформировать КП", "RUN:~/AntiVavilon/a18_quote_generator.py"),
    "leak_audit": ("🔍 Аудит утечек бюджета", "RUN:~/AntiVavilon/a18_cost_leak_finder.py"),
    "manifest_15": ("🌐 Манифест (15 языков)", "TEXT:15-Language Sovereign Manifest Active")
}

def build_keyboard():
    keyboard = []
    for key, (label, _) in COMMANDS.items():
        keyboard.append([InlineKeyboardButton(label, callback_data=key)])
    return InlineKeyboardMarkup(keyboard)

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛡️ <b>A18 OS Sovereign Control Center</b>\nВыберите действие в меню:",
        reply_markup=build_keyboard(),
        parse_mode="HTML"
    )

async def handle_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    key = query.data
    if key in COMMANDS:
        label, action = COMMANDS[key]
        if action.startswith("RUN:"):
            cmd_path = os.path.expanduser(action.split("RUN:")[1])
            try:
                result = subprocess.check_output(cmd_path, shell=True, text=True, stderr=subprocess.STDOUT)
                await query.edit_message_text(result, reply_markup=build_keyboard(), parse_mode="HTML")
            except Exception as e:
                err_text = e.output if hasattr(e, 'output') else str(e)
                await query.edit_message_text(f"❌ Ошибка вызова {label}:\n<code>{err_text}</code>", reply_markup=build_keyboard(), parse_mode="HTML")
        else:
            await query.edit_message_text(f"ℹ️ {label}:\n{action}", reply_markup=build_keyboard())

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CallbackQueryHandler(handle_action))
    
    print("🤖 Бот A18 успешно собран и запускается с новым токеном...")
    app.run_polling()

if __name__ == "__main__":
    main()
