from telebot import apihelper
apihelper.READ_TIMEOUT = 30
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
    b5 = types.InlineKeyboardButton("🎬 Клип 20с", callback_data="gen_clip_20s")
    b6 = types.InlineKeyboardButton("📊 Отчет 0+0=1", callback_data="video_report_001")
    b7 = types.InlineKeyboardButton("⛽ QAZNEFT", callback_data="kazneft_menu")
    markup.add(b1, b2, b3, b4, b5, b6, b7)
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

@bot.message_handler(commands=['hot'])
def cmd_hot_leads(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    import sqlite3
    db = os.path.expanduser("~/AntiVavilon/data/leads_crm.db")
    with sqlite3.connect(db, timeout=10) as conn:
        rows = conn.execute("SELECT id, name, company, email, status, deal_amount_kzt FROM b2b_leads WHERE status IN ('NEGOTIATION','HOT_LEAD','PROPOSAL_SENT','WARM_LEAD') ORDER BY deal_amount_kzt DESC").fetchall()
    if not rows:
        bot.send_message(message.chat.id, "Горячих лидов в воронке нет.")
        return
    for lid, name, comp, email, st, amt in rows:
        txt = (
            f"🔥 <b>ЛИД #{lid}</b> [{st}] — <b>{amt:,} KZT</b>\n"
            f"🏢 {comp} | 👤 {name}\n"
            f"📇 <code>{email}</code>"
        )
        kb = telebot.types.InlineKeyboardMarkup()
        kb.row(
            telebot.types.InlineKeyboardButton("🚀 В работу", callback_data=f"lead_work_{lid}"),
            telebot.types.InlineKeyboardButton("📄 Шаблон КП", callback_data=f"lead_kp_{lid}")
        )
        kb.row(
            telebot.types.InlineKeyboardButton(f"✅ Закрыть WON (+{amt//1000}k)", callback_data=f"lead_won_{lid}")
        )
        bot.send_message(message.chat.id, txt, parse_mode="HTML", reply_markup=kb)

@bot.message_handler(commands=['won'])
def cmd_deal_won(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    import urllib.request
    parts = (message.text or "").split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.send_message(message.chat.id, "Использование: <code>/won &lt;lead_id&gt; [сумма_kzt]</code>", parse_mode="HTML")
        return
    payload = {"lead_id": int(parts[1])}
    if len(parts) >= 3 and parts[2].isdigit():
        payload["amount"] = int(parts[2])
    req = urllib.request.Request(
        "http://127.0.0.1:5005/api/deal/won",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Api-Key": "d4f4cd820a088e57916d98e2dbc6a29c"}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            d = res.get("deal", {})
            bot.send_message(message.chat.id, f"✅ Сделка <b>#{d.get('lead_id')}</b> ({d.get('company')}) закрыта в <b>WON</b> на <b>{d.get('amount')} KZT</b>. Чек поставлен в ОФД.", parse_mode="HTML")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Ошибка закрытия сделки: {e}")

@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    if call.message.chat.id != ALLOWED_CHAT_ID:
        return
    if call.data and call.data.startswith("lead_"):
        import sqlite3, urllib.request
        parts = call.data.split("_")
        action, lid = parts[1], int(parts[2])
        db = os.path.expanduser("~/AntiVavilon/data/leads_crm.db")
        with sqlite3.connect(db, timeout=10) as conn:
            row = conn.execute("SELECT name, company, email, deal_amount_kzt FROM b2b_leads WHERE id=?", (lid,)).fetchone()
            if not row:
                bot.answer_callback_query(call.id, "Лид не найден")
                return
            name, comp, email, amt = row
            if action == "work":
                conn.execute("UPDATE b2b_leads SET status='IN_PROGRESS' WHERE id=?", (lid,))
                conn.commit()
                bot.answer_callback_query(call.id, f"Лид #{lid} взят в работу!")
                bot.send_message(call.message.chat.id, f"🚀 <b>Лид #{lid} ({comp})</b> переведён в <code>IN_PROGRESS</code>.", parse_mode="HTML")
            elif action == "kp":
                bot.answer_callback_query(call.id, "КП сформировано")
                kp = (
                    f"📄 <b>FOLLOW-UP КП ДЛЯ ЛИДА #{lid}</b> (<code>{email}</code>):\n\n"
                    f"Здравствуйте, {name}! Возвращаюсь по проекту для «{comp}».\n"
                    f"Разворачиваем автономный B2B-контур автоматизации и диспетчеризации под ключ за 48 часов без ежемесячной абонплаты за облачные SaaS.\n"
                    f"• Бюджет: <b>{amt:,} KZT</b> (разово).\n"
                    f"• Готовы показать рабочий стенд сегодня за 5 минут. Когда удобно созвониться?"
                )
                bot.send_message(call.message.chat.id, kp, parse_mode="HTML")
            elif action == "won":
                bot.answer_callback_query(call.id, "Фиксирую оплату и ОФД...")
                req = urllib.request.Request(
                    "http://127.0.0.1:5005/api/deal/won",
                    data=json.dumps({"lead_id": lid}).encode("utf-8"),
                    headers={"Content-Type": "application/json", "X-Api-Key": "d4f4cd820a088e57916d98e2dbc6a29c"}
                )
                with urllib.request.urlopen(req, timeout=10) as resp:
                    pass
        return
    if call.data and (call.data.startswith("approve:") or call.data.startswith("regen:")):
        import shutil, threading
        from pathlib import Path
        action, job_id = call.data.split(":", 1)
        base = Path.home() / "AntiVavilon"
        src = base / "outbox" / f"{job_id}_final.mp4"
        if action == "approve":
            if src.exists():
                dst = base / "approved" / src.name
                shutil.copy2(src, dst)
                bot.answer_callback_query(call.id, "✅ Ролик перенесён в approved/")
                cap = (call.message.caption or "") + "\n\n✅ <b>ОДОБРЕНО К ПУБЛИКАЦИИ</b>"
                bot.edit_message_caption(cap, chat_id=call.message.chat.id, message_id=call.message.message_id, parse_mode="HTML", reply_markup=None)
            else:
                bot.answer_callback_query(call.id, "⚠️ Файл уже удалён ротацией", show_alert=True)
        elif action == "regen":
            bot.answer_callback_query(call.id, "🔄 Запущена пересборка Short...")
            threading.Thread(target=lambda: subprocess.run(["python3", str(base / "generate_short.py")]), daemon=True).start()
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


def _run_video_pipeline(chat_id, prompt_text):
    msg = bot.send_message(chat_id, f"🎬 <b>[Азъ -> Добро]</b> Сборка клипа 20с...\nПромпт: <i>{prompt_text}</i>", parse_mode="HTML")
    try:
        cmd = ["python3", os.path.expanduser("~/AntiVavilon/a18_video_extender.py"), prompt_text]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if res.returncode != 0:
            bot.edit_message_text(f"❌ <b>Сбой конвейера:</b>\n<pre>{res.stderr[-1500:]}</pre>", chat_id=chat_id, message_id=msg.message_id, parse_mode="HTML")
            return
        video_file = None
        for line in res.stdout.splitlines():
            if line.startswith("RESULT_FILE:"):
                video_file = line.split("RESULT_FILE:", 1)[1].strip()
        if video_file and os.path.exists(video_file):
            with open(video_file, "rb") as vf:
                bot.send_video(chat_id, vf, caption=f"✅ <b>A18 // Клип 20с готов (0+0=1)</b>\nПромпт: <i>{prompt_text}</i>", parse_mode="HTML")
            bot.delete_message(chat_id, msg.message_id)
        else:
            bot.edit_message_text("⚠️ Скрипт завершился, но файл не найден.", chat_id=chat_id, message_id=msg.message_id)
    except Exception as e:
        bot.edit_message_text(f"❌ Ошибка генерации: {e}", chat_id=chat_id, message_id=msg.message_id)


@bot.message_handler(commands=["short"])
def handle_cmd_short(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    import threading
    bot.send_message(message.chat.id, "🎬 <b>Запускаю генерацию вертикального Short...</b>", parse_mode="HTML")
    threading.Thread(target=lambda: subprocess.run(["python3", os.path.expanduser("~/AntiVavilon/generate_short.py")]), daemon=True).start()

@bot.message_handler(commands=['clip20'])
def handle_clip20(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    parts = message.text.split(" ", 1)
    prompt_text = parts[1].strip() if len(parts) > 1 and parts[1].strip() else "Неоновый город, плюшевый медведь в очках"
    import threading
    threading.Thread(target=_run_video_pipeline, args=(message.chat.id, prompt_text), daemon=True).start()

@bot.callback_query_handler(func=lambda call: call.data in ("gen_clip_20s", "video_report_001"))
def callback_video_extender(call):
    if call.message.chat.id != ALLOWED_CHAT_ID:
        return
    bot.answer_callback_query(call.id)
    if call.data == "gen_clip_20s":
        import threading
        threading.Thread(target=_run_video_pipeline, args=(call.message.chat.id, "Неоновый город, плюшевый медведь в очках"), daemon=True).start()
    elif call.data == "video_report_001":
        subprocess.run(["python3", os.path.expanduser("~/AntiVavilon/a18_video_extender.py"), "--report"])


@bot.message_handler(func=lambda m: m.text in ("🎬 Клип 20с", "📊 Отчет 0+0=1"))
def handle_text_buttons(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    if message.text == "🎬 Клип 20с":
        import threading
        threading.Thread(target=_run_video_pipeline, args=(message.chat.id, "Неоновый город, плюшевый медведь в очках"), daemon=True).start()
    elif message.text == "📊 Отчет 0+0=1":
        subprocess.run(["python3", os.path.expanduser("~/AntiVavilon/a18_video_extender.py"), "--report"])


def _get_env_val(key: str, default: str = "") -> str:
    env_p = Path(__file__).resolve().parent / ".control_channel.env"
    if env_p.exists():
        for line in env_p.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                if k.strip() == key:
                    return v.strip().strip("\"'")
    return os.environ.get(key, default)

def _publish_to_showcase(video_path: str, prompt: str) -> None:
    channel = _get_env_val("AUTO_PUBLISH_CHANNEL")
    offer_url = _get_env_val("OFFER_URL", "https://t.me/Davydov_SP")
    if not channel or not os.path.exists(video_path):
        return
    caption = (
        f"🎬 <b>A18.SYSTEMS // Визуальный синтез (20с)</b>\n"
        f"<i>Сценарий: {prompt}</i>\n\n"
        f"⚡ Заказать персональный AI-клип под ваш трек или бренд 👇"
    )
    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(telebot.types.InlineKeyboardButton("🚀 Заказать клип", url=offer_url))
    try:
        with open(video_path, "rb") as vf:
            bot.send_video(channel, vf, caption=caption, parse_mode="HTML", reply_markup=markup)
    except Exception as e:
        print(f"[Showcase Error] {e}")

@bot.message_handler(func=lambda m: m.chat.id != ALLOWED_CHAT_ID)
def handle_client_funnel(message):
    user = message.from_user
    uname = f"@{user.username}" if user and user.username else f"ID:{message.chat.id}"
    text = (message.text or "").strip()

    if text.startswith("/start"):
        welcome = (
            "🎬 <b>A18.SYSTEMS — Студия генеративного видео</b>\n\n"
            "Создаем 20-секундные клипы с единым сюжетом и звуком под ваш трек, Shorts или рекламу.\n\n"
            "📝 <b>Напишите прямо сюда описание нужного ролика</b> — ваша заявка мгновенно уйдет продюсеру в работу."
        )
        bot.send_message(message.chat.id, welcome, parse_mode="HTML")
        return

    # Пересылаем коммерческую заявку владельцу пульта
    lead_alert = (
        f"💰 <b>НОВАЯ ЗАЯВКА НА КЛИП (0+0=1)</b>\n"
        f"• Клиент: {uname}\n"
        f"• ТЗ: <i>{text}</i>\n\n"
        f"Для запуска в работу ответьте командой:\n<code>/clip20 {text}</code>"
    )
    bot.send_message(ALLOWED_CHAT_ID, lead_alert, parse_mode="HTML")
    bot.send_message(message.chat.id, "✅ Заявка принята! Передали ваш сценарий в производственный контур A18.")



# === A18 LEAD RADAR HANDLER ===
@bot.callback_query_handler(func=lambda call: call.data == "run_lead_radar")
def cb_lead_radar(call):
    if call.message.chat.id != ALLOWED_CHAT_ID:
        return
    bot.answer_callback_query(call.id, "Сканирую биржи...")
    from a18_lead_radar import format_radar_report
    bot.send_message(call.message.chat.id, format_radar_report(), parse_mode="HTML", disable_web_page_preview=True, reply_markup=make_keyboard())

@bot.message_handler(func=lambda m: (m.text or "").strip().lower() in ["/radar", "радар", "🎯 радар заказов"])
def cmd_lead_radar(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    from a18_lead_radar import format_radar_report
    bot.send_message(message.chat.id, format_radar_report(), parse_mode="HTML", disable_web_page_preview=True, reply_markup=make_keyboard())

# === QAZNEFT B2B FUEL & CALIBRATION HANDLER ===
@bot.callback_query_handler(func=lambda call: call.data == "kazneft_menu")
def cb_kazneft_menu(call):
    if call.message.chat.id != ALLOWED_CHAT_ID:
        return
    from kazneft_demo_bridge import kazneft_demo_text
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, kazneft_demo_text(), reply_markup=make_keyboard())

@bot.message_handler(commands=['kazneft', 'calc', 'order', 'setprice', 'setdelivery'])
def handle_qazneft_cmds(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    from a18_bot import handle_kazneft_commands
    raw = (message.text or "").strip()
    res = handle_kazneft_commands(raw, raw.lower())
    if res is not None:
        bot.send_message(message.chat.id, res[0], parse_mode="HTML", reply_markup=make_keyboard())

@bot.message_handler(func=lambda m: bool(m.text) and not m.text.startswith('/'))
def handle_qazneft_freetext(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    from a18_bot import handle_kazneft_commands
    raw = message.text.strip()
    res = handle_kazneft_commands(raw, raw.lower())
    if res is not None:
        bot.send_message(message.chat.id, res[0], parse_mode="HTML", reply_markup=make_keyboard())

# === PLAN_GATE_INTEGRATED & AGENT_GUARD ===
try:
    from agent_guard import check_and_log as _ag_check
except Exception:
    _ag_check = None

from plan_gate import submit_plan as _pg_submit, resolve_plan as _pg_resolve

@bot.message_handler(commands=['plan'])
def cmd_test_plan(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    raw = (message.text or "").replace("/plan", "", 1).strip()
    if not raw:
        bot.send_message(
            message.chat.id,
            "📋 <b>Формат шлюза Plan-and-Confirm:</b>\n"
            "<code>/plan Цель задачи | bash-команда (опционально)</code>\n\n"
            "Пример:\n<code>/plan Проверка места на диске | df -h /data</code>",
            parse_mode="HTML"
        )
        return
    parts = [p.strip() for p in raw.split("|", 1)]
    goal = parts[0]
    cmd = parts[1] if len(parts) > 1 else ""
    _pg_submit(
        source="a18_control_bot (/plan)",
        goal=goal,
        assumptions="Выполнение в рабочем каталоге ~/AntiVavilon с правами текущего пользователя Termux.",
        steps=f"Запуск команды: {cmd}" if cmd else "Подтверждение логического этапа без системной команды.",
        risks="Локальное выполнение в Termux; при необходимости откат вручную.",
        exec_cmd=cmd
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith(("plan_ok_", "plan_no_")))
def cb_plan_gate(call):
    if call.message.chat.id != ALLOWED_CHAT_ID:
        return
    approved = call.data.startswith("plan_ok_")
    plan_id = int(call.data.split("_")[-1])
    bot.answer_callback_query(call.id, "Утверждаю..." if approved else "Отклоняю...")
    report = _pg_resolve(plan_id, approved)
    bot.send_message(call.message.chat.id, report, parse_mode="HTML")

# === COUNCIL_INTEGRATED (/ask & /history) ===
from a18_council import run_council as _run_council, get_history as _get_council_history

@bot.message_handler(commands=['ask'])
def cmd_council_ask(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    q = (message.text or "").replace("/ask", "", 1).strip()
    if not q:
        bot.send_message(message.chat.id, "❓ Напишите вопрос после команды, например:\n<code>/ask Оптимизация маршрутов ГСМ в Костанае</code>", parse_mode="HTML")
        return
    wait_msg = bot.send_message(message.chat.id, "🧠 <i>Собираю голоса Совета A18 (grok, claude, chatgpt, kimi)...</i>", parse_mode="HTML")
    try:
        report = _run_council(q)
        bot.edit_message_text(report[:4000], message.chat.id, wait_msg.message_id, parse_mode="HTML")
    except Exception as e:
        bot.edit_message_text(f"⚠️ Ошибка Совета: <code>{e}</code>", message.chat.id, wait_msg.message_id, parse_mode="HTML")

@bot.message_handler(commands=['history'])
def cmd_council_history(message):
    if message.chat.id != ALLOWED_CHAT_ID:
        return
    bot.send_message(message.chat.id, _get_council_history(5), parse_mode="HTML")

if __name__ == '__main__':
    print("A18 Control Bot запущен...")
    bot.infinity_polling(timeout=10, long_polling_timeout=5)
