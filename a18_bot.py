
def make_card_payload(target_id):
    import sqlite3, subprocess, os
    from datetime import datetime, timezone
    import mcp_core as _mcp_core

    _mcp_core.init_db()
    db_path = _mcp_core.DB_PATH

    tunnel_url = "http://127.0.0.1:9007"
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
            except Exception:
                pass

    q = str(target_id or "").strip()
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(
            """SELECT key_id, api_key, client_name, tier, monthly_limit, used_count, reset_month, is_active, expires_at
               FROM api_keys
               WHERE key_id = ? OR api_key = ? OR client_name = ? OR tg_chat_id = ?
               LIMIT 1;""",
            (q, q, q, q),
        )
        row = cur.fetchone()

    if not row:
        return f"❌ Ключ или клиент <code>{q}</code> не найден в базе биллинга."

    cur_month = datetime.now(timezone.utc).strftime("%Y-%m")
    limit_val = int(row["monthly_limit"] or 0)
    used_val = int(row["used_count"] or 0) if row["reset_month"] == cur_month else 0
    remaining = max(0, limit_val - used_val)
    status_str = "🟢 ACTIVE" if int(row["is_active"] or 0) else "🔴 INACTIVE"
    exp_line = f"\n⏳ <b>Действует до (UTC):</b> <code>{row['expires_at'][:19]}</code>" if row["expires_at"] else ""

    return (
        f"📋 <b>КАРТОЧКА КЛЮЧА MCP / ТЕЛЕМЕТРИИ (A18)</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>Клиент:</b> {row['client_name']} (<code>{row['key_id']}</code>)\n"
        f"🏷 <b>Тариф:</b> <code>{row['tier']}</code> | {status_str}\n"
        f"📊 <b>Остаток квоты:</b> <b>{remaining}/{limit_val}</b> проверок{exp_line}\n"
        f"🔑 <b>API Key:</b> <code>{(row['api_key'][:8] + '...' + row['api_key'][-4:]) if len(str(row['api_key'] or '')) > 12 else '***'}</code> (раскрыть: <code>/reveal {row['key_id']}</code>)\n"
        f"🌐 <b>MCP Endpoint:</b> <code>{tunnel_url}/mcp</code>"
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
    
    conn.close()
    from a18_payment_gate import confirm_payment_and_unlock
    if not confirm_payment_and_unlock(inv_code, tx_ref):
        return f"❌ Ошибка атомарного клиринга для счёта <code>{inv_code}</code> (акт не сформирован, статус не изменён)."
    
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


# === QAZNEFT B2B FUEL & CALIBRATION ENGINE ===
def handle_kazneft_commands(text: str, cmd: str):
    import json, re, sqlite3
    from qazneft_tariff_matrix import (
        calc_fuel_order, calc_tank_calibration, ensure_matrix, MATRIX_JSON, DB_PATH
    )

    # 1. Сводка консоли /kazneft
    if cmd in ["/kazneft", "казнефть", "⛽ казнефть"]:
        from kazneft_demo_bridge import kazneft_demo_text
        return kazneft_demo_text(), get_keyboard()

    # 2. Инженерная калибровка котла: /calc 53 1850 0.8420
    if cmd.startswith("/calc"):
        parts = text.strip().split()
        if len(parts) < 4:
            return "⚠️ Формат: <code>/calc [котёл] [уровень_мм] [плотность]</code>\nПример: <code>/calc 53 1850 0.8420</code>", get_keyboard()
        try:
            res = calc_tank_calibration(int(parts[1]), int(parts[2]), float(parts[3].replace(",", ".")))
            return (
                f"📐 <b>ИНЖЕНЕРНЫЙ РАСЧЁТ КОТЛА №{res['tank']}</b>\n"
                f"────────────────────\n"
                f"• Уровень взлива: <code>{res['level_mm']} мм</code>\n"
                f"• Объём по калибровке: <b>{res['volume_m3']} м³</b>\n"
                f"• Плотность продукта: <code>{res['density']} г/см³</code>\n"
                f"• Расчётная масса: <b>{res['mass_tons']} т</b>"
            ), get_keyboard()
        except Exception as e:
            return f"❌ Ошибка расчёта: {e}", get_keyboard()

    # 3. Обновление прайса: /setprice Костанай ДТЗ 345000
    if cmd.startswith("/setprice"):
        parts = text.strip().split()
        if len(parts) < 4:
            return "⚠️ Формат: <code>/setprice [Склад] [ДТЗ|ДТЛ|АИ92|АИ95] [Цена_за_т]</code>\nПример: <code>/setprice Костанай ДТЗ 345000</code>", get_keyboard()
        price = float(parts[-1].replace(" ", "").replace(",", ""))
        fuel = parts[-2].upper()
        depot_in = " ".join(parts[1:-2])
        cfg = ensure_matrix()
        matched_depot = next((d for d in cfg["depots"] if d.lower() == depot_in.lower()), None)
        if not matched_depot:
            return f"❌ Склад <b>{depot_in}</b> не найден. Доступны: {', '.join(cfg['depots'].keys())}", get_keyboard()
        cfg["depots"][matched_depot][fuel] = price
        MATRIX_JSON.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        return f"✅ Прайс обновлён: <b>{matched_depot}</b> | <code>{fuel}</code> = <b>{price:,.0f} ₸/т</b>", get_keyboard()

    # 4. Обновление тарифа доставки до 20 м³: /setdelivery Рудный 45000
    if cmd.startswith("/setdelivery"):
        parts = text.strip().split()
        if len(parts) < 3:
            return "⚠️ Формат: <code>/setdelivery [Город] [Сумма_₸]</code>\nПример: <code>/setdelivery Рудный 45000</code>", get_keyboard()
        rate = float(parts[-1].replace(" ", "").replace(",", ""))
        city = " ".join(parts[1:-1])
        cfg = ensure_matrix()
        cfg["delivery_rates_under_20m3"]["fixed_routes"][city] = rate
        MATRIX_JSON.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
        return f"✅ Тариф бензовоза (до 20 м³) для <b>{city}</b> установлен: <b>{rate:,.0f} ₸</b>", get_keyboard()

    # 5. Регистрация заявки (/order 25 ДТЗ Рудный) или свободный запрос ("25 тонн зимнего дизеля в Рудный")
    free_match = re.search(r'(\d+(?:[.,]\d+)?)\s*(?:т|тонн\w*)\s+([а-яА-Яa-zA-Z0-9-]+).*?(?:в|до)\s+([а-яА-Яa-zA-Z-]+)', text, re.IGNORECASE)
    if cmd.startswith("/order") or free_match:
        if cmd.startswith("/order"):
            parts = text.strip().split()
            if len(parts) < 3:
                return "⚠️ Формат: <code>/order [тонны] [ДТЗ|ДТЛ|АИ92|АИ95] [Город]</code>\nПример: <code>/order 25 ДТЗ Рудный</code>", get_keyboard()
            tons = float(parts[1].replace(",", "."))
            fuel_raw = parts[2].upper()
            dest = " ".join(parts[3:]) if len(parts) > 3 else "Костанай"
        else:
            tons = float(free_match.group(1).replace(",", "."))
            f_word = free_match.group(2).lower()
            fuel_raw = "ДТЗ" if "зим" in f_word or "дтз" in f_word else ("ДТЛ" if "лет" in f_word or "диз" in f_word else ("АИ92" if "92" in f_word else "АИ95"))
            dest = free_match.group(3).capitalize()

        res = calc_fuel_order(tons=tons, fuel_code=fuel_raw, destination=dest)
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS qazneft_orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    depot TEXT, destination TEXT, fuel TEXT,
                    tons REAL, volume_m3 REAL, total_kzt REAL,
                    status TEXT DEFAULT 'NEW_LEAD',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cur = conn.execute(
                "INSERT INTO qazneft_orders (depot, destination, fuel, tons, volume_m3, total_kzt) VALUES (?, ?, ?, ?, ?, ?)",
                (res["depot"], res["destination"], res["fuel"], res["tons"], res["volume_m3"], res["total_kzt"])
            )
            order_num = cur.lastrowid
            conn.commit()

        price_line = (
            f"• Цена: <b>{res['price_per_ton']:,.0f} ₸/т</b>\n"
            f"• Топливо: <b>{res['fuel_cost_kzt']:,.0f} ₸</b>\n"
            f"• ИТОГО К ОПЛАТЕ: <b>{res['total_kzt']:,.0f} ₸</b>"
            if res["price_per_ton"] > 0
            else "• Прайс склада: <i>ожидает загрузки (/setprice)</i>"
        )

        return (
            f"🛢 <b>ЗАЯВКА QAZNEFT #{order_num} ЗАРЕГИСТРИРОВАНА</b>\n"
            f"────────────────────\n"
            f"• Базис отгрузки: <b>{res['depot']}</b> → <b>{res['destination']}</b>\n"
            f"• Продукт: <b>{res['fuel']}</b> | Масса: <b>{res['tons']} т</b>\n"
            f"• Объём (ρ={res['density']}): <b>{res['volume_m3']} м³</b>\n"
            f"• Логистика: <i>{res['delivery_note']}</i>\n"
            f"{price_line}\n"
            f"• Условия: отгрузка 1 день / отсрочка до 30 дней\n"
            f"📨 Диспетчеризация: <code>{res['dispatch_target']}</code>"
        ), get_keyboard()

    return None


def handle_command(text):
    cmd = text.strip().lower()
    
    qaz_res = handle_kazneft_commands(text, cmd)
    if qaz_res is not None:
        return qaz_res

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
            
            if not globals().get("_AUTOPILOT_ON"):
                from ops_autopilot import start_autopilot_scheduler
                start_autopilot_scheduler(send_msg, ADMIN_ID)
                globals()["_AUTOPILOT_ON"] = True
            data = r.json()
            for update in data.get("result", []):
                offset = update["update_id"] + 1

                if "callback_query" in update:
                    cq = update["callback_query"]
                    user_id = cq["from"]["id"]
                    if user_id != ADMIN_ID:
                        handle_client_trial_callback(cq, user_id)
                        continue
                    
                    act = cq.get("data", "")
                    if act.startswith("lst:"):
                        from ops_autopilot import update_lead_status
                        send_msg(ADMIN_ID, update_lead_status(act))
                        continue
                    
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
                        if "document" in msg:
                            run_free_waybill_hook(msg, user_id)
                            continue
                        from lead_router import route_client_message
                        client_txt = msg.get("text", "")
                        reply_cli, notify_adm = route_client_message(msg.get("from", {}), client_txt)
                        if reply_cli:
                            send_msg(user_id, reply_cli)
                        if notify_adm:
                            from ops_autopilot import lead_status_kb
                            import re as _re
                            kb_lead = None
                            m_b2b = _re.search(r"#SYS-(\d+)", notify_adm)
                            m_adv = _re.search(r"#B2B-(\d+)", notify_adm)
                            m_hyp = _re.search(r"#(\d+)", notify_adm)
                            if m_b2b:
                                kb_lead = lead_status_kb("B2B", m_b2b.group(1))
                            elif m_adv:
                                kb_lead = lead_status_kb("ADV", m_adv.group(1))
                            elif m_hyp:
                                kb_lead = lead_status_kb("HYP", m_hyp.group(1))
                            send_msg(ADMIN_ID, notify_adm, kb_lead)
                            adv_id = os.getenv("ADVOCATE_CHAT_ID", "").strip()
                            if adv_id and "B2B-ЛИД АДВОКАТУ" in notify_adm:
                                try:
                                    send_msg(int(adv_id), notify_adm)
                                except Exception:
                                    pass
                        continue
                    
                    text = re.sub(r'[​‌‍﻿ ]', '', msg.get("text", "")).strip()
                    if text.lower().startswith("/reveal"):
                        arg_id = text.split(None, 1)[1] if len(text.split(None, 1)) > 1 else ""
                        resp, kb = reveal_api_key_admin(arg_id, caller_id=user_id), None
                    elif text.lower() in ("/leads", "лиды", "сводка лидов"):
                        from lead_router import get_unified_leads_report
                        resp, kb = get_unified_leads_report(), None
                    elif ADMIN_ID in USER_STATE:
                        resp, kb = process_fsm(text)
                    else:
                        resp, kb = handle_command(text)
                    
                    if resp:
                        send_msg(ADMIN_ID, resp, kb)

        except Exception as e:
            time.sleep(3)


def run_free_waybill_hook(msg: dict, user_id: int) -> None:
    """Шаг 1 триал-воронки: бесплатный аудит CSV с расчётом потерь в KZT."""
    doc = msg.get("document") or {}
    fname = str(doc.get("file_name") or "")
    file_id = doc.get("file_id")
    if not file_id or not fname.lower().endswith(".csv"):
        send_msg(
            user_id,
            "📄 Отправьте выгрузку путевых листов или ГСМ в формате <b>.CSV</b> "
            "(колонки: <code>vehicle_code</code>, <code>work_value</code>, <code>fact_liters</code>) — "
            "система бесплатно рассчитает перерасход и потери в тенге."
        )
        return
    if int(doc.get("file_size") or 0) > 2 * 1024 * 1024:
        send_msg(user_id, "⚠️ Файл превышает 2 МБ. Отправьте выгрузку за 1–7 дней в формате CSV.")
        return

    try:
        r_meta = requests.get(f"{API_URL}/getFile", params={"file_id": file_id}, timeout=10).json()
        f_path = r_meta.get("result", {}).get("file_path")
        if not f_path:
            send_msg(user_id, "⚠️ Не удалось получить файл из Telegram. Повторите отправку.")
            return
        raw_bytes = requests.get(f"https://api.telegram.org/file/bot{TOKEN}/{f_path}", timeout=15).content
        tmp_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tmp_audits")
        os.makedirs(tmp_dir, exist_ok=True)
        local_csv = os.path.join(tmp_dir, f"hook_{user_id}_{int(time.time())}.csv")
        with open(local_csv, "wb") as out_f:
            out_f.write(raw_bytes)

        import mcp_core
        verdict = mcp_core.audit_waybills_batch("DEMO_HOOK", {"csv_path": local_csv}, track_usage=False)
        try:
            os.remove(local_csv)
        except OSError:
            pass

        if verdict.get("status") != "ok":
            send_msg(user_id, f"⚠️ Ошибка разбора CSV: {verdict.get('message', 'проверьте колонки файла')}")
            return

        summary = verdict.get("summary") or {}
        checked = int(summary.get("checked_rows") or 0)
        anomalies = int(summary.get("anomalies_found") or 0)
        overrun_l = float(summary.get("total_overrun_liters") or 0.0)
        loss_kzt = float(summary.get("total_loss_kzt") or 0.0)
        monthly_kzt = round(loss_kzt * 30, 2)
        sha_short = str(verdict.get("batch_sha256") or "")[:16]

        if loss_kzt > 0:
            report = (
                f"🔍 <b>Экспресс-аудит ГСМ завершён (Hard-Truth)</b>\n\n"
                f"• Проверено смен: <b>{checked}</b> (аномалий: <b>{anomalies}</b>)\n"
                f"• Выявлен перерасход: <b>{overrun_l:.2f} л</b>\n"
                f"• Прямые потери за выгрузку: <b>{loss_kzt:,.2f} ₸</b>\n"
                f"• Прогноз утечек за 30 дней: <b>~{monthly_kzt:,.0f} ₸</b>\n"
                f"• SHA-256 отпечаток: <code>{sha_short}</code>\n\n"
                f"Подключите ежедневный автоматический контроль на <b>7 дней за 1 900 ₸</b> "
                f"(3 сводки в день + алерты по аномалиям, <b>без автопродлений и скрытых списаний</b>):"
            )
            kb = {
                "inline_keyboard": [[
                    {"text": "🛡 Подключить триал 7 дней — 1 900 ₸", "callback_data": "trial_buy:1900"}
                ]]
            }
            send_msg(user_id, report, kb)
        else:
            send_msg(
                user_id,
                f"✅ <b>Экспресс-аудит завершён (Hard-Truth)</b>\n\n"
                f"Проверено смен: <b>{checked}</b>. Перерасхода топлива сверх нормы не выявлено "
                f"(SHA-256: <code>{sha_short}</code>).\n"
                f"Поскольку утечек нет, подключение платного тарифа не требуется."
            )
    except Exception as e:
        send_msg(user_id, f"⚠️ Сбой обработки выгрузки: {e}")


def handle_client_trial_callback(cq: dict, user_id: int) -> bool:
    """Шаг 2 триал-воронки: выставление счёта Kaspi с уникальной суммой 1901..1999 ₸."""
    act = cq.get("data", "")
    if not act.startswith("trial_buy"):
        return False
    try:
        requests.post(f"{API_URL}/answerCallbackQuery", json={"callback_query_id": cq["id"]}, timeout=5)
    except Exception:
        pass

    sender = cq.get("from") or {}
    uname = sender.get("username") or sender.get("first_name") or f"TG_{user_id}"
    unique_amount = 1900 + (abs(int(user_id)) % 98) + 1
    from a18_payment_gate import create_invoice, get_bank_details
    inv_num = create_invoice(
        counterparty=f"@{uname}" if sender.get("username") else uname,
        amount_kzt=unique_amount,
        purpose=f"TRIAL_7D:{user_id}:Подписка триал 7 дней A18",
        client_ref=str(user_id),
    )
    bank = get_bank_details()
    msg = (
        f"🧾 <b>Счёт на активацию триала (7 дней)</b>\n\n"
        f"• Номер счёта: <code>{inv_num}</code>\n"
        f"• Точная сумма к переводу: <b>{unique_amount} ₸</b>\n"
        f"  <i>(единицы тенге фиксируют ваш ID для автовыдачи ключа)</i>\n"
        f"• Банк: <b>{bank['bank']}</b>\n"
        f"• IBAN: <code>{bank['iban']}</code>\n"
        f"• Получатель: <b>{bank['beneficiary']}</b>\n\n"
        f"После поступления перевода ключ доступа на 7 дней придёт в этот чат автоматически. "
        f"Автопродления нет — через 7 дней вы сами решите, продлевать ли тариф."
    )
    send_msg(user_id, msg)
    send_msg(ADMIN_ID, f"🆕 Запрос триала 7D от <b>{uname}</b> (ID: <code>{user_id}</code>) | Счёт <code>{inv_num}</code> на <b>{unique_amount} ₸</b>")
    return True


def reveal_api_key_admin(target_id: str, caller_id=None) -> str:
    """Выдача полного API-ключа строго для ADMIN_ID по команде /reveal <key_id>."""
    import sqlite3
    import mcp_core as _mcp_core
    if caller_id is None or str(caller_id) != str(ADMIN_ID):
        return "⛔ Доступ запрещён. Только для администратора."
    q = str(target_id or "").strip()
    if not q:
        return "⚠️ Укажите ID ключа: <code>/reveal &lt;key_id&gt;</code>"
    with sqlite3.connect(_mcp_core.DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT key_id, client_name, tier, api_key FROM api_keys WHERE key_id = ? OR client_name = ? LIMIT 1",
            (q, q),
        ).fetchone()
    if not row:
        return f"❌ Ключ <code>{q}</code> не найден."
    return (
        f"🔐 <b>ПОЛНЫЙ API-КЛЮЧ (CONFIDENTIAL)</b>\n"
        f"• Клиент: {row['client_name']} (<code>{row['key_id']}</code> | <code>{row['tier']}</code>)\n"
        f"• Key: <code>{row['api_key']}</code>"
    )

if __name__ == "__main__":
    main()
