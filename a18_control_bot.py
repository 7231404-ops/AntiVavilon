import re
import os
import re
import subprocess
import json
import time
import telebot
from telebot import types

ALERT_SCRIPT = os.path.expanduser('~/AntiVavilon/send_tg_alert.sh')
METRICS_LOG = os.path.expanduser('~/AntiVavilon/logs/cron_metrics.log')
BOT_TOKEN = None
ALLOWED_CHAT_ID = None

if os.path.exists(ALERT_SCRIPT):
    with open(ALERT_SCRIPT, 'r') as f:
        content = f.read()
        m_tok = re.search(r'BOT_TOKEN="([^"]+)"', content)
        m_chat = re.search(r'CHAT_ID="([^"]+)"', content)
        if m_tok: BOT_TOKEN = m_tok.group(1)
        if m_chat: ALLOWED_CHAT_ID = int(m_chat.group(1))

if not BOT_TOKEN or not ALLOWED_CHAT_ID:
    print("Ошибка: Не удалось извлечь BOT_TOKEN или CHAT_ID")
    exit(1)

bot = telebot.TeleBot(BOT_TOKEN)

DEMONS = [
    ("Радио-ядро", "a18_radio_engine.py"),
    ("Watcher A23", "a23_watcher.py"),
    ("Веб-интерфейс", "a18_interface.py"),
    ("Ферма ботов", "bot_farm_engine.py"),
    ("Пульт TG", "a18_admin_bot.py")
]

def check_auth(message):
    return message.chat.id == ALLOWED_CHAT_ID

def get_process_uptime(script_name):
    cmd = f"ps -o etime,args -A | grep '{script_name}' | grep -v grep | awk '{{print $1}}' | head -n 1"
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    uptime = res.stdout.strip()
    return uptime if uptime else None

def get_disk_info():
    res = subprocess.run("df -h $HOME | tail -1", shell=True, capture_output=True, text=True)
    parts = res.stdout.split()
    return f"{parts[2]} / {parts[1]} (Свободно: {parts[3]})" if len(parts) >= 4 else "N/A"

def get_cron_stats():
    ok_count, fail_count, broken_count = 0, 0, 0
    if os.path.exists(METRICS_LOG):
        day_ago = time.time() - 86400
        with open(METRICS_LOG, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line.strip())
                    if entry.get('timestamp', 0) >= day_ago:
                        status = entry.get('status')
                        if status == 0: ok_count += 1
                        elif status == -1: broken_count += 1
                        else: fail_count += 1
                except Exception: pass
    return ok_count, fail_count, broken_count

def get_sys_status():
    demon_status = []
    for title, script in DEMONS:
        res = subprocess.run(f"pgrep -f {script}", shell=True, capture_output=True, text=True)
        if res.returncode == 0:
            pid = res.stdout.strip().split()[0]
            demon_status.append(f"🟢 <code>{script}</code> (PID: {pid})")
        else:
            demon_status.append(f"🔴 <code>{script}</code> (OFFLINE)")

    df_res = subprocess.run("df -h $HOME | tail -1", shell=True, capture_output=True, text=True)
    disk_info = df_res.stdout.split()
    disk_free = disk_info[3] if len(disk_info) >= 4 else "N/A"

    ok_c, fail_c, broken_c = get_cron_stats()

    text = (
        "🎛 <b>A18 CONTROL PANEL: СТАТУС</b>\n\n"
        "<b>Фоновые демоны (24/7):</b>\n" + "\n".join(demon_status) + "\n\n"
        f"<b>Cron метрики (24ч):</b>\n"
        f"✅ Успешно: <b>{ok_c}</b> | ❌ Ошибок: <b>{fail_c}</b>\n\n"
        f"💾 Свободно на диске: <b>{disk_free}</b>"
    )
    return text

def build_full_dashboard():
    demon_lines = []
    for title, script in DEMONS:
        uptime = get_process_uptime(script)
        if uptime:
            demon_lines.append(f"  ├ 🟢 <b>{title}</b>: аптайм <code>{uptime}</code>")
        else:
            demon_lines.append(f"  ├ 🔴 <b>{title}</b>: <code>DOWN</code>")
    if demon_lines:
        demon_lines[-1] = demon_lines[-1].replace("├", "└")

    ok_c, fail_c, broken_c = get_cron_stats()
    total_runs = ok_c + fail_c + broken_c
    sla = (ok_c / total_runs * 100) if total_runs > 0 else 100.0
    disk_str = get_disk_info()
    date_str = time.strftime('%d.%m.%Y %H:%M')

    report = (
        f"📊 <b>A18 MONOLITH // DAILY DASHBOARD</b>\n"
        f"<i>Фиксация: {date_str}</i>\n\n"
        f"<b>1. Статус демонов (24/7):</b>\n"
        + "\n".join(demon_lines) + "\n\n"
        f"<b>2. Cron-пайплайн (за 24ч):</b>\n"
        f"  ├ Всего запусков: <b>{total_runs}</b>\n"
        f"  ├ ✅ Успешно: <b>{ok_c}</b>\n"
        f"  ├ 🚨 Ошибок: <b>{fail_c}</b>\n"
        f"  ├ ⏸ Circuit Breaker: <b>{broken_c}</b>\n"
        f"  └ 📈 Успешность (SLA): <b>{sla:.1f}%</b>\n\n"
        f"<b>3. Накопитель:</b>\n"
        f"  └ 💾 Диск: <code>{disk_str}</code>\n\n"
        f"🛡 <i>Контур стабилен.</i>"
    )
    return report

def make_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=2)
    b_refresh = types.InlineKeyboardButton("🔄 Обновить", callback_data="refresh")
    b_dash = types.InlineKeyboardButton("📊 Дашборд", callback_data="get_dashboard")
    b_radio = types.InlineKeyboardButton("📻 Лог радио", callback_data="view_radio_log")
    b_restart = types.InlineKeyboardButton("⚡ Watchdog", callback_data="trigger_watchdog")
    b_pkill = types.InlineKeyboardButton("🧹 Очистка", callback_data="clean_zombies")
    b_logs = types.InlineKeyboardButton("📜 Ошибки", callback_data="view_errors")
    kb.add(b_refresh, b_dash)
    kb.add(b_radio, b_restart)
    kb.add(b_pkill, b_logs)
    return kb

@bot.message_handler(commands=['start', 'status'])
def cmd_status(message):
    if not check_auth(message): return
    bot.send_message(message.chat.id, get_sys_status(), parse_mode="HTML", reply_markup=make_keyboard())

@bot.message_handler(commands=['report', 'dash', 'dashboard'])
def cmd_report(message):
    if not check_auth(message): return
    bot.send_message(message.chat.id, build_full_dashboard(), parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    if call.message.chat.id != ALLOWED_CHAT_ID: return

    if call.data == "refresh":
        bot.edit_message_text(get_sys_status(), chat_id=call.message.chat.id, message_id=call.message.message_id, parse_mode="HTML", reply_markup=make_keyboard())
        bot.answer_callback_query(call.id, "Обновлено")

    elif call.data == "get_dashboard":
        bot.send_message(call.message.chat.id, build_full_dashboard(), parse_mode="HTML")
        bot.answer_callback_query(call.id, "Дашборд сформирован")

    elif call.data == "view_radio_log":
        res = subprocess.run("tail -n 15 $HOME/AntiVavilon/data/radio.log $HOME/AntiVavilon/data/engine.log 2>/dev/null", shell=True, capture_output=True, text=True)
        out = res.stdout.strip()
        bot.send_message(call.message.chat.id, f"📻 <b>Лог радио-ядра:</b>\n<pre>{out or 'Логи пусты'}</pre>", parse_mode="HTML")
        bot.answer_callback_query(call.id)

    elif call.data == "trigger_watchdog":
        subprocess.run("bash $HOME/AntiVavilon/watchdog.sh", shell=True)
        bot.answer_callback_query(call.id, "Watchdog запущен")
        time.sleep(1)
        bot.edit_message_text(get_sys_status(), chat_id=call.message.chat.id, message_id=call.message.message_id, parse_mode="HTML", reply_markup=make_keyboard())

    elif call.data == "clean_zombies":
        subprocess.run("pkill -f 'shorts_generator|ai_content_factory' 2>/dev/null", shell=True)
        bot.answer_callback_query(call.id, "Зависшие процессы сброшены")

    elif call.data == "view_errors":
        errors = []
        if os.path.exists(METRICS_LOG):
            with open(METRICS_LOG, 'r') as f:
                for line in f.readlines()[-30:]:
                    try:
                        e = json.loads(line.strip())
                        if e.get('status') not in [0, None]:
                            t_str = time.strftime('%H:%M:%S', time.localtime(e.get('timestamp', 0)))
                            errors.append(f"[{t_str}] <code>{e.get('task')}</code> (код {e.get('status')})")
                    except: pass
        msg = "<b>Последние ошибки:</b>\n" + ("\n".join(errors) if errors else "🎉 Ошибок нет за последнее время!")
        bot.send_message(call.message.chat.id, msg, parse_mode="HTML")
        bot.answer_callback_query(call.id)

if __name__ == '__main__':
    print("A18 Control Bot запущен...")
    bot.infinity_polling(timeout=10, long_polling_timeout=5)
