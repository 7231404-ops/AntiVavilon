import os
import time
import threading
import sqlite3
import hashlib
import json
import datetime
import requests
from flask import Flask, request, jsonify

def load_env(path):
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))

load_env(os.path.expanduser("~/AntiVavilon/client.env"))

app = Flask(__name__)
COMPANY_BRAND = os.getenv("CLIENT_COMPANY", "AntiVavilon CRM")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
CHAT_ID = os.getenv("ADMIN_CHAT_ID", "")
DEFAULT_AMOUNT = int(os.getenv("DEFAULT_DEAL_AMOUNT", "150000"))
CURRENCY = os.getenv("CURRENCY", "KZT")
DB_PATH = os.path.expanduser("~/AntiVavilon/data/leads_crm.db")
FINANCE_DB = os.path.expanduser("~/AntiVavilon/finance.db")
OFD_DB = os.path.expanduser("~/AntiVavilon/ofd_queue.db")

PUBLIC_FORM_KEY = "d4f4cd820a088e57916d98e2dbc6a29c"
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "d6a8ea93a974a8eb789a2f7c895da3cf93c684084e63b3e1")
API_KEY = PUBLIC_FORM_KEY  # обратная совместимость для landing.html

_RATE_LIMIT_STORE = {}

def check_rate_limit(ip: str, limit: int = 5, window_sec: int = 600) -> bool:
    now = time.time()
    hits = [t for t in _RATE_LIMIT_STORE.get(ip, []) if now - t < window_sec]
    if len(hits) >= limit:
        _RATE_LIMIT_STORE[ip] = hits
        return False
    hits.append(now)
    _RATE_LIMIT_STORE[ip] = hits
    return True

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(f"CREATE TABLE IF NOT EXISTS b2b_leads (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, name TEXT, company TEXT, email TEXT, status TEXT, reply_text TEXT, deal_amount_kzt INTEGER DEFAULT {DEFAULT_AMOUNT})")

def save_lead(data):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    amount = int(data.get("amount", DEFAULT_AMOUNT))
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO b2b_leads (created_at, name, company, email, status, reply_text, deal_amount_kzt) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (now, data.get("name", "Не указано"), data.get("company", "N/A"), data.get("email", "N/A"), data.get("status", "NEW_REPLY"), data.get("reply", data.get("text", "Без комментария")), amount))
        conn.commit()
        return cur.lastrowid, amount

def send_telegram_card(lead_id, data, amount):
    msg = (
        f"💰 **B2B-ЛИД #{lead_id} // {COMPANY_BRAND}**\n\n"
        f"👤 **Контакт:** `{data.get('name', 'Не указано')}`\n"
        f"🏢 **Компания:** `{data.get('company', 'N/A')}`\n"
        f"📧 **Email:** `{data.get('email', 'N/A')}`\n"
        f"📌 **Статус:** `{data.get('status', 'NEW_REPLY')}`\n"
        f"💵 **Потенциал чека:** `{amount} {CURRENCY}`\n\n"
        f"💬 **Запрос клиента:**\n_{data.get('reply', data.get('text', 'Без комментария'))}_"
    )
    kb = {
        "inline_keyboard": [
            [{"text": "🚀 Взять в работу", "callback_data": f"lead_work_{lead_id}"}, {"text": "📄 Шаблон КП", "callback_data": f"lead_kp_{lead_id}"}],
            [{"text": f"✅ Сделка закрыта (+{amount//1000}k)", "callback_data": f"lead_won_{lead_id}"}]
        ]
    }
    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown", "reply_markup": kb}, timeout=10)

def get_demo_pitch():
    return (
        "📦 **КОРОБОЧНОЕ РЕШЕНИЕ: АВТОНОМНЫЙ B2B-ДИСПЕТЧЕР & CRM В TELEGRAM**\n\n"
        "Разворачиваем за 48 часов закрытый контур обработки заявок без ежемесячной абонентской платы за облачные SaaS:\n\n"
        "1️⃣ **Мгновенный захват лидов:** Обращения с сайта, рекламы и почты падают напрямую в рабочий Telegram с карточкой клиента.\n"
        "2️⃣ **Закрытие сделок в 1 клик:** Формирование КП, смена статуса и фиксация кассы прямо из чата.\n"
        "3️⃣ **100% контроль и безопасность:** Локальная база данных (SQLite) на вашем узле — без утечек в чужие облака и зависимости от подписок.\n"
        "4️⃣ **Авто-сводки руководителю:** Ежедневный отчёт по лидам и выручке в заданное время.\n\n"
        f"💳 **Стоимость внедрения под ключ:** `{DEFAULT_AMOUNT} {CURRENCY}` (разовый платёж).\n"
        "Готовы показать работу живого стенда за 5 минут!"
    )

def bot_worker():
    offset = 0
    while True:
        try:
            return  # getUpdates отключен, поллинг ведет a18_control_bot.py
            r = requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates", params={"offset": offset, "timeout": 20}, timeout=25).json()
            for upd in r.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message")
                if msg and str(msg.get("chat", {}).get("id")) == str(CHAT_ID):
                    txt = msg.get("text", "").strip()
                    if txt == "/demo":
                        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": get_demo_pitch(), "parse_mode": "Markdown"})
                    elif txt == "/stats":
                        with sqlite3.connect(DB_PATH) as conn:
                            total = conn.execute("SELECT COUNT(*) FROM b2b_leads").fetchone()[0]
                            won = conn.execute("SELECT COUNT(*) FROM b2b_leads WHERE status='WON'").fetchone()[0]
                            cash = conn.execute("SELECT COALESCE(SUM(deal_amount_kzt),0) FROM b2b_leads WHERE status='WON'").fetchone()[0]
                            pipe = conn.execute("SELECT COALESCE(SUM(deal_amount_kzt),0) FROM b2b_leads WHERE status!='WON'").fetchone()[0]
                        rep = f"📊 **СВОДКА CRM ({COMPANY_BRAND})**\n• Всего лидов: `{total}`\n• Закрыто сделок: `{won}`\n• В работе (воронка): `{pipe} {CURRENCY}`\n• **Касса (WON):** `{cash} {CURRENCY}`"
                        requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": rep, "parse_mode": "Markdown"})

                cb = upd.get("callback_query")
                if not cb:
                    continue

                print(f"DEBUG: Получено нажатие кнопки! Данные: {cb.get('data')}")

                data = cb.get("data", "")
                cb_id = cb["id"]
                if data.startswith("lead_"):
                    parts = data.split("_")
                    action, lead_id = parts[1], int(parts[2])
                    with sqlite3.connect(DB_PATH) as conn:
                        row = conn.execute("SELECT name, company, email, deal_amount_kzt FROM b2b_leads WHERE id=?", (lead_id,)).fetchone()
                        if not row:
                            requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery", json={"callback_query_id": cb_id, "text": "Лид не найден"})
                            continue
                        name, company, email, amount = row
                        if action == "work":
                            conn.execute("UPDATE b2b_leads SET status='IN_PROGRESS' WHERE id=?", (lead_id,))
                            conn.commit()
                            requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery", json={"callback_query_id": cb_id, "text": f"Лид #{lead_id} взят в работу!"})
                            requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": f"🚀 **Лид #{lead_id} ({company})** переведён в статус `IN_PROGRESS`.", "parse_mode": "Markdown"})
                        elif action == "kp":
                            requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery", json={"callback_query_id": cb_id, "text": "Формирую КП..."})
                            kp_text = (
                                f"📄 **ГОТОВОЕ КП ДЛЯ ЛИДА #{lead_id}** (`{email}`):\n\n"
                                f"Здравствуйте, {name}!\n"
                                f"Для компании «{company}» мы развернём автономный узел диспетчеризации и телеметрии в Telegram без ежемесячной абонентской платы за облачные SaaS-сервисы.\n\n"
                                f"• **Срок запуска:** 48 часов\n"
                                f"• **Инфраструктура:** Локальный контур (ваш сервер/ПК) + SQLite.\n"
                                f"• **Стоимость:** {amount} {CURRENCY} (единоразово).\n\n"
                                f"Готовы обсудить детали?"
                            )
                            requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": kp_text, "parse_mode": "Markdown"})
                        elif action == "won":
                            conn.execute("UPDATE b2b_leads SET status='WON' WHERE id=?", (lead_id,))
                            conn.commit()
                            requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery", json={"callback_query_id": cb_id, "text": f"Сделка #{lead_id} закрыта!"})
                            requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": f"🎉 **Касса пополнена!** Лид #{lead_id} ({company}) переведен в статус `WON`. Сумма: `{amount} {CURRENCY}`.", "parse_mode": "Markdown"})
        except Exception as e:
            print(f"Bot error: {e}")
            time.sleep(5)

@app.route('/cards')
def cards_page():
    with open('/data/data/com.termux/files/home/AntiVavilon/templates/cards.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/')
def landing():
    with open('/data/data/com.termux/files/home/AntiVavilon/templates/landing.html', 'r', encoding='utf-8') as f:
        html = f.read().replace('__API_KEY__', API_KEY)
    return html
@app.route('/calc')
def calc_page():
    calc_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates', 'calc.html')
    with open(calc_path, 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/lead-webhook', methods=['POST'])
def handle_lead():
    client_ip = request.headers.get('CF-Connecting-IP') or request.remote_addr or 'unknown'
    if not check_rate_limit(client_ip):
        return jsonify({"status": "error", "message": "Too many requests"}), 429
    if request.headers.get('X-Api-Key') != PUBLIC_FORM_KEY:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"status": "error", "message": "No data"}), 400
    for field, max_len in (("name", 120), ("company", 160), ("email", 160), ("reply", 1000)):
        if field in data and data[field] is not None:
            data[field] = str(data[field]).strip()[:max_len]
    lead_id, amount = save_lead(data)
    send_telegram_card(lead_id, data, amount)
    return jsonify({"status": "ok", "lead_id": lead_id}), 200

@app.route('/leads', methods=['GET'])
def get_leads():
    if request.headers.get('X-Api-Key') != ADMIN_API_KEY:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM b2b_leads ORDER BY id DESC LIMIT 50").fetchall()
        return jsonify([dict(r) for r in rows])
def daily_report_worker():
    report_file = os.path.expanduser("~/AntiVavilon/data/last_report.txt")
    while True:
        try:
            now = datetime.datetime.now()
            today_str = now.strftime("%Y-%m-%d")
            last_report = ""
            if os.path.exists(report_file):
                with open(report_file, "r") as f:
                    last_report = f.read().strip()
            if now.hour == 18 and now.minute == 0 and last_report != today_str:
                with sqlite3.connect(DB_PATH) as conn:
                    total = conn.execute("SELECT COUNT(*) FROM b2b_leads").fetchone()[0]
                    won = conn.execute("SELECT COUNT(*) FROM b2b_leads WHERE status='WON'").fetchone()[0]
                    cash = conn.execute("SELECT COALESCE(SUM(deal_amount_kzt),0) FROM b2b_leads WHERE status='WON'").fetchone()[0]
                    pipe = conn.execute("SELECT COALESCE(SUM(deal_amount_kzt),0) FROM b2b_leads WHERE status!='WON'").fetchone()[0]
                rep = f"📊 **ЕЖЕДНЕВНАЯ СВОДКА CRM ({COMPANY_BRAND})**\n• Всего лидов: `{total}`\n• Закрыто сделок: `{won}`\n• В работе (воронка): `{pipe} {CURRENCY}`\n• **Касса (WON):** `{cash} {CURRENCY}`\n\n#ЕжедневныйОтчет"
                requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": rep, "parse_mode": "Markdown"})
                with open(report_file, "w") as f:
                    f.write(today_str)
                print(f"Отчет за {today_str} отправлен.")
        except Exception as e:
            print(f"Report error: {e}")
        time.sleep(30)


def close_deal_atomic(lead_id: int, override_amount=None):
    now_iso = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    now_ts = int(time.time())
    with sqlite3.connect(DB_PATH, timeout=10, isolation_level=None) as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT name, company, email, status, deal_amount_kzt FROM b2b_leads WHERE id=?", (lead_id,)).fetchone()
        if not row:
            return None, "Лид не найден"
        name, company, email, prev_status, db_amount = row
        if prev_status == 'WON':
            return None, f"Сделка #{lead_id} уже закрыта (WON)"
        amount = int(override_amount) if override_amount is not None else int(db_amount or DEFAULT_AMOUNT)
        cur = conn.execute("UPDATE b2b_leads SET status='WON', deal_amount_kzt=? WHERE id=? AND COALESCE(status,'') != 'WON'", (amount, lead_id))
        if cur.rowcount == 0:
            return None, f"Сделка #{lead_id} уже закрыта (WON)"
        conn.execute("COMMIT")

    # Запись в finance.db (совместимо со старыми и новыми отчётами)
    label = f"B2B #{lead_id}: {company}"
    with sqlite3.connect(FINANCE_DB, timeout=10) as fconn:
        fconn.execute(
            """CREATE TABLE IF NOT EXISTS transactions (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                amount REAL,
                currency TEXT DEFAULT 'KZT',
                service_name TEXT,
                product TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                paid_at TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        fconn.execute(
            "INSERT INTO transactions (user_id, amount, currency, service_name, product, status, created_at, paid_at, updated_at) VALUES (?, ?, ?, ?, ?, 'paid', ?, ?, ?)",
            (int(CHAT_ID or 0), float(amount), CURRENCY, label, label, now_iso, now_iso, now_iso)
        )
        fconn.commit()

    # Постановка фискального чека с SHA-256 в ofd_queue.db
    receipt_payload = {
        "receipt_id": f"A18-B2B-{lead_id}-{now_ts}",
        "lead_id": lead_id,
        "client": company,
        "contact": name,
        "amount": amount,
        "currency": CURRENCY,
        "timestamp": now_iso
    }
    raw_json = json.dumps(receipt_payload, ensure_ascii=False, sort_keys=True)
    sha256_hash = hashlib.sha256(raw_json.encode("utf-8")).hexdigest()
    receipt_payload["sha256"] = sha256_hash
    final_json = json.dumps(receipt_payload, ensure_ascii=False)

    with sqlite3.connect(OFD_DB, timeout=10) as oconn:
        oconn.execute("CREATE TABLE IF NOT EXISTS receipts (id INTEGER PRIMARY KEY AUTOINCREMENT, payload TEXT, status TEXT, created_at INTEGER)")
        oconn.execute("INSERT INTO receipts (payload, status, created_at) VALUES (?, 'QUEUED', ?)", (final_json, now_ts))
        oconn.commit()

    res = {
        "lead_id": lead_id,
        "company": company,
        "name": name,
        "email": email,
        "amount": amount,
        "currency": CURRENCY,
        "sha256": sha256_hash
    }
    if BOT_TOKEN and CHAT_ID:
        msg = (
            f"💰 **КАССА ПОПОЛНЕНА + ОФД ЧЕК В ОЧЕРЕДИ**\n\n"
            f"• Сделка: `#{lead_id}` ({company}) → `WON`\n"
            f"• Сумма: `{amount} {CURRENCY}`\n"
            f"• SHA-256 чека: `{sha256_hash[:16]}...`"
        )
        try:
            requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json={"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"}, timeout=8)
        except Exception:
            pass
    return res, None

@app.route('/api/deal/won', methods=['POST'])
def api_deal_won():
    if request.headers.get('X-Api-Key') != ADMIN_API_KEY:
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    data = request.json or {}
    lead_id = int(data.get("lead_id", 0))
    amount = data.get("amount")
    if not lead_id:
        return jsonify({"status": "error", "message": "lead_id required"}), 400
    res, err = close_deal_atomic(lead_id, amount)
    if err:
        code_status = 409 if "уже закрыта" in err else 404
        return jsonify({"status": "error", "message": err}), code_status
    return jsonify({"status": "ok", "deal": res}), 200



import mcp_core
from flask import request as _mcp_req, jsonify as _mcp_jsonify

@app.route("/mcp", methods=["POST"])
def a18_mcp_gateway():
    rpc = _mcp_req.get_json(silent=True) or {}
    rpc_id = rpc.get("id")
    method = rpc.get("method", "")
    params = rpc.get("params", {})
    api_key = _mcp_req.headers.get("X-API-Key") or params.get("api_key") or "demo_free_key"

    if method == "initialize":
        return _mcp_jsonify({
            "jsonrpc": "2.0",
            "id": rpc_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "a18-fuel-audit", "version": "1.0.0"}
            }
        })
    elif method == "notifications/initialized":
        return "", 202
    elif method == "tools/list":
        return _mcp_jsonify({
            "jsonrpc": "2.0",
            "id": rpc_id,
            "result": {
                "tools": [{
                    "name": "check_fuel_anomaly",
                    "description": "Проверка расхода ГСМ и рисков ОФД по закрытым нормативам РК (с учётом зимних коэффициентов и фиксацией SHA-256).",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "vehicle_code": {"type": "string"},
                            "work_value": {"type": "number"},
                            "fact_liters": {"type": "number"},
                            "temp_c": {"type": "number"},
                            "idempotency_key": {"type": "string"}
                        },
                        "required": ["vehicle_code", "work_value", "fact_liters"]
                    }
                }, {
                    "name": "audit_waybills_batch",
                    "description": "Пакетный аудит путевых листов с нормализацией техники, индивидуальными SHA-256 чекпоинтами и коммерческой сводкой в KZT.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "rows": {"type": "array", "items": {"type": "object", "properties": {
                                "date": {"type": "string"}, "vehicle_code": {"type": "string"},
                                "work_value": {"type": "number"}, "fact_liters": {"type": "number"},
                                "temp_c": {"type": "number"}, "price_per_liter": {"type": "number"}
                            }, "required": ["date", "vehicle_code", "work_value", "fact_liters", "temp_c"]}},
                            "csv_path": {"type": "string"},
                            "idempotency_key": {"type": "string"}
                        },
                        "oneOf": [{"required": ["rows"]}, {"required": ["csv_path"]}]
                    }
                }]
            }
        })
    elif method == "tools/call":
        tool_name = params.get("name", "check_fuel_anomaly")
        tool_args = params.get("arguments", params)
        if tool_name not in ("check_fuel_anomaly", "audit_waybills_batch"):
            return _mcp_jsonify({"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32602, "message": "Unknown tool"}})
        if not isinstance(tool_args, dict):
            return _mcp_jsonify({"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32602, "message": "Tool arguments must be an object"}})
        try:
            preflight_units = 1 if tool_name == "check_fuel_anomaly" else mcp_core.batch_units(tool_args)
        except (OSError, TypeError, ValueError) as exc:
            return _mcp_jsonify({"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32602, "message": "Некорректный batch input", "data": {"billing_code": "INVALID_INPUT", "detail": str(exc)}}})
        idem_key = str(tool_args.get("idempotency_key") or __import__("uuid").uuid4())
        tool_args = {**tool_args, "idempotency_key": idem_key}
        request_json = __import__("json").dumps(
            {"tool_name": tool_name, "arguments": tool_args},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        )
        request_sha256 = hashlib.sha256(request_json.encode("utf-8")).hexdigest()
        billing = mcp_core.reserve_quota(api_key, tool_name, preflight_units, idem_key, request_sha256)
        if not billing["ok"]:
            rpc_code = -32012 if billing["billing_code"] in ("QUOTA_EXHAUSTED", "KEY_INACTIVE") else -32010
            if billing["billing_code"] in ("IDEMPOTENCY_CONFLICT", "BILLING_IN_PROGRESS"):
                rpc_code = -32013
            return _mcp_jsonify({"jsonrpc": "2.0", "id": rpc_id, "error": {
                "code": rpc_code,
                "message": "Запрос отклонён биллингом.",
                "data": {
                    "billing_code": billing["billing_code"],
                    "balance_remaining": billing["balance_remaining"],
                    "required_units": billing["required_units"],
                },
            }})
        if billing.get("duplicate"):
            verdict = billing["result"]
        else:
            try:
                if tool_name == "check_fuel_anomaly":
                    verdict = mcp_core.evaluate_fuel_shift(api_key, tool_args, track_usage=False)
                    actual_units = 1
                else:
                    verdict = mcp_core.audit_waybills_batch(api_key, tool_args, track_usage=False)
                    row_results = verdict.get("row_results", [])
                    checked_rows = sum(1 for row in row_results if row.get("status") == "ok")
                    actual_units = max(1, checked_rows) if row_results else 0
                verdict = mcp_core.finalize_quota(
                    api_key, tool_name, actual_units, idem_key, request_sha256, verdict,
                )
            except Exception as exc:
                mcp_core.release_quota(api_key, idem_key)
                return _mcp_jsonify({"jsonrpc": "2.0", "id": rpc_id, "error": {
                    "code": -32603,
                    "message": "Не удалось завершить обработку и биллинг.",
                    "data": {"billing_code": "BILLING_ABORTED", "detail": str(exc)},
                }})
        return _mcp_jsonify({
            "jsonrpc": "2.0",
            "id": rpc_id,
            "result": {
                "content": [{"type": "text", "text": __import__("json").dumps(verdict, ensure_ascii=False, indent=2)}],
                "structuredContent": verdict
            }
        })
    return _mcp_jsonify({"jsonrpc": "2.0", "id": rpc_id, "error": {"code": -32601, "message": "Method not found"}})


if __name__ == '__main__':
    init_db()
    threading.Thread(target=bot_worker, daemon=True).start()
    threading.Thread(target=daily_report_worker, daemon=True).start()
    print("Starting webhook listener on port 5005...")
    app.run(host='0.0.0.0', port=5005)
