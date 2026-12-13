#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import subprocess
import json
import time
import telebot
from telebot import types

ENV_FILE = os.path.expanduser("~/AntiVavilon/.control_channel.env")
ALERT_SCRIPT = os.path.expanduser("~/AntiVavilon/send_tg_alert.sh")
METRICS_LOG = os.path.expanduser("~/AntiVavilon/logs/cron_metrics.log")

BOT_TOKEN = None
ALLOWED_CHAT_ID = None

def read_val(filepath, prefix):
    if not os.path.exists(filepath):
        return None
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith(prefix + "="):
                val = line.split("=", 1)[1].strip()
                return val.strip("\"'")
    return None

BOT_TOKEN = read_val(ENV_FILE, "TELEGRAM_BOT_TOKEN") or read_val(ALERT_SCRIPT, "BOT_TOKEN")
chat_val = read_val(ENV_FILE, "TELEGRAM_CHAT_ID") or read_val(ALERT_SCRIPT, "CHAT_ID")
if chat_val and chat_val.isdigit():
    ALLOWED_CHAT_ID = int(chat_val)

if not BOT_TOKEN or not ALLOWED_CHAT_ID:
    print(f"Ошибка конфига: BOT_TOKEN={BOT_TOKEN}, CHAT_ID={ALLOWED_CHAT_ID}")
    sys.exit(1)

bot = telebot.TeleBot(BOT_TOKEN)
from scripts.mesh_control_bot import register_handlers, _status_text as mesh_status_text
register_handlers(bot, ALLOWED_CHAT_ID)

def get_sys_status():
    uptime = subprocess.run("uptime", shell=True, capture_output=True, text=True).stdout.strip()
    mem = subprocess.run("free -m 2>/dev/null || cat /proc/meminfo | head -n 4", shell=True, capture_output=True, text=True).stdout.strip()
    return f"⚡ <b>A18 OS Status</b>\n<pre>{uptime}\n\n{mem}</pre>"

def make_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    b1 = types.InlineKeyboardButton("Радио", callback_data="view_radio_log")
    b2 = types.InlineKeyboardButton("Watchdog", callback_data="trigger_watchdog")
    b3 = types.InlineKeyboardButton("Очистить зомби", callback_data="clean_zombies")
    b4 = types.InlineKeyboardButton("Ошибки", callback_data="view_errors")
    markup.add(b1, b2, b3, b4)
    return markup

@bot.message_handler(commands=['start', 'status'])
def handle_start(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    status = get_sys_status()
    if (message.text or "").split(maxsplit=1)[0].split("@", 1)[0] == "/status":
        status += "\n\n" + mesh_status_text()
    bot.send_message(message.chat.id, status, parse_mode="HTML", reply_markup=make_keyboard())

@bot.message_handler(commands=['code'])
def handle_code(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    task = message.text.replace('/code', '', 1).strip()
    if not task:
        bot.reply_to(message, "ℹ️ Использование: <code>/code Напиши скрипт...</code>", parse_mode="HTML")
        return

    status_msg = bot.reply_to(message, "🧠 <b>Локальный ИИ (Qwen GGUF) генерирует и верифицирует код...</b>", parse_mode="HTML")
    try:
        coder_script = os.path.expanduser("~/AntiVavilon/a18_self_coder.py")
        res = subprocess.run(
            [sys.executable, coder_script, task],
            capture_output=True, text=True, timeout=45,
            cwd=os.path.expanduser("~/AntiVavilon")
        )
        out = (res.stdout or res.stderr or "Нет вывода").strip()
        if len(out) > 3800:
            out = out[:3800] + "\n...[Обрезано]"
        bot.edit_message_text(
            f"🚀 <b>Результат:</b>\n<pre>{out}</pre>",
            chat_id=message.chat.id,
            message_id=status_msg.message_id,
            parse_mode="HTML"
        )
    except subprocess.TimeoutExpired:
        bot.edit_message_text("❌ Таймаут выполнения (более 45 сек).", chat_id=message.chat.id, message_id=status_msg.message_id)
    except Exception as e:
        bot.edit_message_text(f"❌ Ошибка: {e}", chat_id=message.chat.id, message_id=status_msg.message_id)

@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    if call.message.chat.id != ALLOWED_CHAT_ID:
        return
    if call.data == "view_radio_log":
        res = subprocess.run("tail -n 15 $HOME/AntiVavilon/data/radio.log 2>/dev/null", shell=True, capture_output=True, text=True)
        out = res.stdout.strip()
        bot.send_message(call.message.chat.id, f"📻 <b>Лог радио:</b>\n<pre>{out or 'Пусто'}</pre>", parse_mode="HTML")
        bot.answer_callback_query(call.id)
    elif call.data == "trigger_watchdog":
        subprocess.run("bash $HOME/AntiVavilon/watchdog.sh", shell=True)
        bot.answer_callback_query(call.id, "Watchdog запущен")
    elif call.data == "clean_zombies":
        subprocess.run("pkill -f 'shorts_generator|ai_content_factory' 2>/dev/null", shell=True)
        bot.answer_callback_query(call.id, "Зомби очищены")
    elif call.data == "view_errors":
        errors = []
        if os.path.exists(METRICS_LOG):
            with open(METRICS_LOG, "r", encoding="utf-8") as f:
                for line in f.readlines()[-20:]:
                    try:
                        e = json.loads(line.strip())
                        if e.get('status') not in [0, None]:
                            errors.append(f"<code>{e.get('task')}</code> ({e.get('status')})")
                    except: pass
        msg = "<b>Ошибки:</b>\n" + ("\n".join(errors) if errors else "🎉 Ошибок нет!")
        bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
        bot.answer_callback_query(call.id)

if __name__ == '__main__':
    print("A18 Control Bot запущен...")
    bot.infinity_polling(timeout=10, long_polling_timeout=5)
