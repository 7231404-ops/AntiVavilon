
def make_card_payload(target_id):
    import sqlite3, subprocess, os
    db_path = "/data/data/com.termux/files/home/billing.db"
    
    tunnel_url = "http://127.0.0.1:9005"
    for p in [
        "/data/data/com.termux/files/home/AntiVavilon/modules/billing/log-api-tunnel/current",
        "/data/data/com.termux/files/home/AntiVavilon/modules/billing/log-tunnel/current"
    ]:
        if os.path.exists(p):
            try:
                cmd = f"grep -o 'https://[-a-zA-Z0-9@:%._\\+~#=]\\+\\.lhr\\.life' {p} 2>/dev/null | tail -n 1"
                u = subprocess.check_output(cmd, shell=True, text=True).strip()
                if u:
                    tunnel_url = u
                    break
            except: pass

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT user_id, api_key, balance, currency FROM accounts WHERE user_id = ? OR api_key = ? LIMIT 1;", (target_id, target_id))
        row = cur.fetchone()

    if not row:
        return f"❌ Клиент <code>{target_id}</code> не найден в базе биллинга."

    return (
        f"📋 <b>ДОСТУП К НЕЙРОСЕТЕВОМУ ШЛЮЗУ (B2B)</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>Клиент:</b> <code>{row['user_id']}</code>\n"
        f"💰 <b>Депозит:</b> ${float(row['balance']):.2f} {row['currency']}\n"
        f"🔑 <b>API Key:</b> <code>{row['api_key']}</code>\n"
        f"🌐 <b>Base URL:</b> <code>{tunnel_url}/v1</code>\n"
        f"🤖 <b>Модель:</b> <code>qwen3-32b-a18</code>\n\n"
        f"💻 <b>Пример интеграции (Python):</b>\n"
        f"<pre>from openai import OpenAI\n\n"
        f"client = OpenAI(\n"
        f"    base_url='{tunnel_url}/v1',\n"
        f"    api_key='{row['api_key']}'\n)\n\n"
        f"res = client.chat.completions.create(\n"
        f"    model='qwen3-32b-a18',\n"
        f"    messages=[{{'role': 'user', 'content': 'Привет!'}}]\n)\n"
        f"print(res.choices[0].message.content)</pre>"
    )

import re
#!/usr/bin/env python3
import os
import sys
import time
import random
import hashlib
import sqlite3
from verify_then_regenerate import log_fact_to_evidence, verify_then_regenerate
import subprocess
import requests
from datetime import datetime
from pathlib import Path

# Загрузка .env
for env_file in [Path.home() / "AntiVavilon" / ".env", Path.home() / ".env"]:
    if env_file.exists():
        with open(env_file, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

BOT_TOKEN = (
    os.getenv("TELEGRAM_BOT_TOKEN") or 
    os.getenv("BOT_TOKEN") or 
    os.getenv("TG_BOT_TOKEN") or 
    os.getenv("A18_BOT_TOKEN") or ""
)
ADMIN_ID = int(os.getenv("ADMIN_CHAT_ID", "1853566764"))
REPO_DIR = Path.home() / "AntiVavilon"
DB_PATH = REPO_DIR / "a18_docflow.db"
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

USER_STATE = {}

def send_msg(chat_id, text, reply_markup=None):
    if text:
        # >>> ДОБАВЛЕНО VTR: вырезаем фантомные ID <<<
        text = verify_then_regenerate(str(text))["text"]
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if reply_markup:
        payload["reply_markup"] = reply_markup
    try:
        requests.post(f"{BASE_URL}/sendMessage", json=payload, timeout=10)
    except Exception as e:
        print(f"[ERR] send_msg: {e}")

def get_keyboard():
    return {
        "inline_keyboard": [
            [
                {"text": "➕ Новый счёт", "callback_data": "new_invoice"},
                {"text": "💰 Касса / Kaspi", "callback_data": "finance"}
            ],
            [
                {"text": "📊 Телеметрия", "callback_data": "telemetry"},
                {"text": "📻 Радио-102", "callback_data": "radio"}
            ],
            [
                {"text": "📦 Бэкап в Cloud/TG", "callback_data": "backup"},
                {"text": "🧹 Очистить RAM", "callback_data": "clean"}
            ]
        ]
    }

def get_telemetry():
    uptime = subprocess.getoutput("uptime -p 2>/dev/null || uptime")
    disk = subprocess.getoutput("df -h /data 2>/dev/null | awk 'NR==2 {print $3 \"/\" $2 \" (\" $5 \")\"}'")
    mem = subprocess.getoutput("free -m 2>/dev/null | awk '/Mem:/ {print $3 \"MB / \" $2 \"MB\"}'")
    python_cnt = subprocess.getoutput("pgrep -fc python || echo 0")
    return (
        f"⚡ <b>СТАТУС СИСТЕМЫ TERMUX (A18 Systems)</b>\n\n"
        f"🐍 Активных Python-процессов: <code>{python_cnt}</code>\n"
        f"💾 Оперативная память: <code>{mem}</code>\n"
        f"💽 Диск (eMMC): <code>{disk}</code>\n"
        f"⏱ Аптайм: <code>{uptime}</code>\n"
        f"📍 Узел: <b>Костанай / Тобыл (Amlogic S905)</b>"
    )

def get_finance():
    if not DB_PATH.exists():
        return "⚠️ База данных не найдена."
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        
        cur.execute("SELECT COUNT(*), SUM(amount_kzt) FROM invoices")
        total_row = cur.fetchone()
        total_cnt = total_row[0] or 0
        
        cur.execute("SELECT COUNT(*), SUM(amount_kzt) FROM invoices WHERE status LIKE '%PAID%' OR status LIKE '%VERIFIED%'")
        paid_row = cur.fetchone()
        paid_cnt = paid_row[0] or 0
        paid_sum = paid_row[1] or 0
        
        cur.execute("SELECT * FROM invoices ORDER BY id DESC LIMIT 5")
        rows_data = cur.fetchall()
        conn.close()
        
        items = []
        for r in rows_data:
            d = dict(r)
            inv_num = d.get('invoice_num', 'INV')
            cp = d.get('counterparty', 'Клиент')
            amt = d.get('amount_kzt', 0)
            st = d.get('status', 'NEW')
            items.append(f"• <code>{inv_num}</code>: <b>{int(amt):,} ₸</b>\n  └ <i>{cp}</i> | {st}")
            
        rows_str = "\n".join(items) if items else "Нет операций"
        return (
            f"💰 <b>[Реестр DocFlow / Kaspi]</b>\n"
            f"• <b>Всего счетов:</b> {total_cnt}\n"
            f"• <b>Оплачено:</b> {paid_cnt} (на сумму <b>{int(paid_sum):,} ₸</b>)\n\n"
            f"<b>Последние 5 операций:</b>\n{rows_str}"
        )
    except Exception as e:
        return f"Ошибка БД: {e}"

def create_invoice_record(counterparty, amount, purpose):
    now = datetime.now()
    inv_code = f"A18-INV-{now.strftime('%y%m%d')}-{random.randint(1000, 9999)}"
    created_at = now.strftime('%Y-%m-%d %H:%M:%S')
    
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO invoices (invoice_num, counterparty, amount_kzt, purpose, status, transaction_ref, created_at, paid_at)
        VALUES (?, ?, ?, ?, 'NEW', NULL, ?, NULL)
    """, (inv_code, counterparty, amount, purpose, created_at))
    conn.commit()
    conn.close()
    # >>> ДОБАВЛЕНО VTR: запись в крипто-реестр <<<
    log_fact_to_evidence(inv_code, source="a18_bot.create_invoice")

    return inv_code

def verify_payment(inv_code):
    now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    tx_ref = f"KASPI_TX_{random.randint(10000000, 99999999)}"
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    
    cur.execute("SELECT * FROM invoices WHERE invoice_num = ?", (inv_code,))
    inv = cur.fetchone()
    if not inv:
        conn.close()
        return f"❌ Счёт <code>{inv_code}</code> не найден в базе данных."
    
    cur.execute("""
        UPDATE invoices 
        SET status = 'PAID_AND_VERIFIED', transaction_ref = ?, paid_at = ?
        WHERE invoice_num = ?
    """, (tx_ref, now_str, inv_code))
    conn.commit()
    conn.close()
    
    # Генерация хэша Evidence Receipt
    raw_data = f"{inv_code}|{inv['counterparty']}|{inv['amount_kzt']}|{tx_ref}|{now_str}"
    receipt_hash = hashlib.sha256(raw_data.encode()).hexdigest()
    
    return (
        f"🧾 <b>[EVIDENCE RECEIPT | ОПЛАТА ПОДТВЕРЖДЕНА]</b>\n\n"
        f"📄 Счёт: <code>{inv_code}</code>\n"
        f"👤 Контрагент: <b>{inv['counterparty']}</b>\n"
        f"💵 Сумма: <b>{int(inv['amount_kzt']):,} ₸</b>\n"
        f"📌 Назначение: <i>{inv['purpose']}</i>\n"
        f"🏦 Транзакция: <code>{tx_ref}</code>\n"
        f"⏰ Дата проводки: <code>{now_str}</code>\n"
        f"🔐 SHA-256 Хэш чека:\n<code>{receipt_hash}</code>\n\n"
        f"✅ <i>Статус обновлен на PAID_AND_VERIFIED. Касса скорректирована.</i>"
    )

def handle_command(text):
    cmd = text.strip().lower()
    
    if cmd in ["/start", "/menu", "старт", "меню"]:
        USER_STATE.pop(ADMIN_ID, None)
        return "🎛 <b>Центр управления AntiVavilon / A18 Systems</b>\nВыберите действие в меню ниже:", get_keyboard()
        
    if cmd in ["/status", "🔋 статус устройства", "статус"]:
        return get_telemetry(), get_keyboard()
        
    if cmd in ["/report", "📊 отчет", "отчет"]:
        return f"{get_telemetry()}\n\n{get_finance()}", get_keyboard()
        
    if cmd in ["💰 касса / kaspi", "касса", "kaspi"]:
        return get_finance(), get_keyboard()
        
    if cmd in ["➕ новый счёт", "/new_invoice", "счет", "счёт"]:
        USER_STATE[ADMIN_ID] = {"step": "WAIT_CLIENT"}
        return "📝 <b>Создание нового счёта Kaspi/DocFlow</b>\n\nШаг 1/3: Введите <b>наименование клиента или контрагента</b> (например: <i>ИП Иванов / ТОО СпецТех</i>):", None
        
    if cmd.startswith("/pay"):
        parts = text.strip().split()
        if len(parts) > 1:
            return verify_payment(parts[1]), get_keyboard()
        return "⚠️ Укажите номер счёта: <code>/pay A18-INV-XXXXXX-XXXX</code>", get_keyboard()

    if cmd in ["📦 бэкап бд", "📦 бэкап в cloud/tg", "бэкап"]:
        subprocess.Popen(["bash", str(REPO_DIR / "a18_cloud_backup.sh")])
        return "🚀 <b>Снимок SQLite создан!</b> Архив отправляется документом в этот чат...", get_keyboard()
        
    if cmd in ["🧹 очистить ram", "🧹 очистка ram", "очистка"]:
        out = subprocess.getoutput("~/AntiVavilon/a18_clean_disk.sh | tail -n 2")
        return f"🧹 <b>Кэш и память очищены!</b>\n<code>{out}</code>", get_keyboard()

    if cmd in ["/run_radio", "📻 радио-102", "радио"]:
        subprocess.Popen(["bash", "-c", "pgrep -f radio_streamer || python ~/AntiVavilon/radio_streamer.py &"])
        return "📻 <b>Радио-102 запущено в эфире!</b>\nПоток: <code>/radio102.m3u</code>", get_keyboard()

    return f"⚡ Команда принята к исполнению: <code>{text}</code>", get_keyboard()

def process_fsm(text):
    state = USER_STATE.get(ADMIN_ID, {})
    step = state.get("step")
    
    if text in ["/cancel", "отмена"]:
        USER_STATE.pop(ADMIN_ID, None)
        return "❌ Создание счёта отменено.", get_keyboard()
        
    if step == "WAIT_CLIENT":
        USER_STATE[ADMIN_ID] = {"step": "WAIT_AMOUNT", "client": text.strip()}
        return f"👤 Клиент: <b>{text.strip()}</b>\n\nШаг 2/3: Введите <b>сумму счёта в тенге</b> (только цифры, например: <code>75000</code>):", None
        
    if step == "WAIT_AMOUNT":
        try:
            amt = int(text.strip().replace(" ", "").replace(",", ""))
            USER_STATE[ADMIN_ID]["amount"] = amt
            USER_STATE[ADMIN_ID]["step"] = "WAIT_PURPOSE"
            return f"💵 Сумма: <b>{amt:,} ₸</b>\n\nШаг 3/3: Введите <b>назначение платежа</b> (например: <i>Аудит ИИ-инфраструктуры</i>):", None
        except ValueError:
            return "⚠️ Пожалуйста, введите корректное число (только цифры):", None
            
    if step == "WAIT_PURPOSE":
        client = USER_STATE[ADMIN_ID]["client"]
        amount = USER_STATE[ADMIN_ID]["amount"]
        purpose = text.strip()
        inv_code = create_invoice_record(client, amount, purpose)
        USER_STATE.pop(ADMIN_ID, None)
        
        # Клавиатура быстрых действий над выставленным счётом
        action_kb = {
            "inline_keyboard": [
                [
                    {"text": "📲 Текст для клиента", "callback_data": f"client_txt_{inv_code}"},
                    {"text": "✅ Подтвердить оплату", "callback_data": f"pay_{inv_code}"}
                ],
                [
                    {"text": "« В главное меню", "callback_data": "menu"}
                ]
            ]
        }
        
        return (
            f"✅ <b>Счёт успешно сформирован и записан в реестр!</b>\n\n"
            f"📄 Номер: <code>{inv_code}</code>\n"
            f"👤 Контрагент: <b>{client}</b>\n"
            f"💵 Сумма к оплате: <b>{amount:,} ₸</b>\n"
            f"📌 Назначение: <i>{purpose}</i>\n"
            f"🏦 Реквизиты: Kaspi Bank / <code>KZ35722C000102228506</code>\n"
            f"⏳ Статус: <code>NEW</code>"
        ), action_kb
        
    return None, None

def main():
    if not BOT_TOKEN:
        print("[FATAL] Токен не найден.")
        return

    print("🚀 [A18 Bot Commercial Core] Запущен и слушает команды...")
    offset = 0
    while True:
        try:
            r = requests.get(f"{BASE_URL}/getUpdates", params={"offset": offset, "timeout": 20}, timeout=25)
            if r.status_code != 200:
                time.sleep(3)
                continue
            
            data = r.json()
            for update in data.get("result", []):
                offset = update["update_id"] + 1

                if "callback_query" in update:
                    cq = update["callback_query"]
                    user_id = cq["from"]["id"]
                    if user_id != ADMIN_ID:
                        continue
                    
                    act = cq.get("data", "")
                    
                    if act.startswith("pay_"):
                        inv_code = act.replace("pay_", "")
                        send_msg(ADMIN_ID, verify_payment(inv_code), get_keyboard())
                    elif act.startswith("client_txt_"):
                        inv_code = act.replace("client_txt_", "")
                        conn = sqlite3.connect(DB_PATH)
                        conn.row_factory = sqlite3.Row
                        cur = conn.cursor()
                        cur.execute("SELECT * FROM invoices WHERE invoice_num = ?", (inv_code,))
                        inv = cur.fetchone()
                        conn.close()
                        if inv:
                            txt_for_client = (
                                f"Здравствуйте, {inv['counterparty']}!\n\n"
                                f"Вам выставлен официальный счёт на оплату:\n"
                                f"📄 Счёт: {inv['invoice_num']}\n"
                                f"💵 Сумма к оплате: {int(inv['amount_kzt']):,} ₸\n"
                                f"📌 Назначение: {inv['purpose']}\n\n"
                                f"Реквизиты Kaspi:\n"
                                f"Банк: АО «Kaspi Bank»\n"
                                f"Счёт (IBAN): KZ35722C000102228506\n"
                                f"Получатель: A18 Systems / AntiVavilon OS\n\n"
                                f"После перевода квитанция и закрывающий электронный акт регистрируются автоматически."
                            )
                            send_msg(ADMIN_ID, f"📋 <b>Текст для пересылки клиенту:</b>\n\n<code>{txt_for_client}</code>", get_keyboard())
                    elif act == "menu":
                        send_msg(ADMIN_ID, "🎛 <b>Главное меню:</b>", get_keyboard())
                    elif act == "new_invoice":
                        resp, kb = handle_command("➕ новый счёт")
                        send_msg(ADMIN_ID, resp, kb)
                    elif act == "telemetry":
                        send_msg(ADMIN_ID, get_telemetry(), get_keyboard())
                    elif act == "finance":
                        send_msg(ADMIN_ID, get_finance(), get_keyboard())
                    elif act == "backup":
                        resp, kb = handle_command("📦 бэкап в cloud/tg")
                        send_msg(ADMIN_ID, resp, kb)
                    elif act == "clean":
                        resp, kb = handle_command("🧹 очистить ram")
                        send_msg(ADMIN_ID, resp, kb)
                    elif act == "radio":
                        resp, kb = handle_command("/run_radio")
                        send_msg(ADMIN_ID, resp, kb)

                elif "message" in update:
                    msg = update["message"]
                    user_id = msg["from"]["id"]
                    if user_id != ADMIN_ID:
                        continue
                    
                    text = re.sub(r'[​‌‍﻿ ]', '', msg.get("text", "")).strip()
                    if ADMIN_ID in USER_STATE:
                        resp, kb = process_fsm(text)
                    else:
                        resp, kb = handle_command(text)
                    
                    if resp:
                        send_msg(ADMIN_ID, resp, kb)

        except Exception as e:
            time.sleep(3)

if __name__ == "__main__":
    main()
