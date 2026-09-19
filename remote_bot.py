
def run_b2b_audit(cid, command_text):
    import subprocess
    parts = command_text.strip().split()
    if len(parts) < 2:
        tg_send(cid, "ℹ️ Использование: `/audit domain.kz` или `/audit https://site.kz`")
        return
    target_url = parts[1]
    tg_send(cid, f"🛰 Запущен суверенный аудит узла: `{target_url}`...")
    try:
        script_path = Path(__file__).resolve().parent / "scripts" / "audit_lead_funnel.py"
        res = subprocess.run(
            ["/data/data/com.termux/files/usr/bin/python3", str(script_path), "B2B Клиент", target_url],
            capture_output=True, text=True, timeout=30
        )
        if res.returncode == 0 and res.stdout:
            tg_send(cid, res.stdout)
        else:
            err = res.stderr or "Сбой формирования отчета"
            tg_send(cid, f"⚠️ Ошибка аудита: {err}")
    except Exception as e:
        tg_send(cid, f"❌ Сбой вызова аудитора: {e}")


def handle_audit_command(chat_id: str, text: str):
    """Обработчик команды /audit <домен>"""
    import subprocess
    parts = text.strip().split()
    if len(parts) < 2:
        dispatch_tg_text(chat_id, "ℹ️ Использование: `/audit domain.kz` или `/audit https://site.kz`")
        return
    
    target_url = parts[1]
    dispatch_tg_text(chat_id, f"🛰 Запущен суверенный аудит узла: `{target_url}`...")
    
    try:
        script_path = Path(__file__).resolve().parent / "scripts" / "audit_lead_funnel.py"
        res = subprocess.run(
            ["/data/data/com.termux/files/usr/bin/python3", str(script_path), "B2B Клиент", target_url],
            capture_output=True, text=True, timeout=30
        )
        if res.returncode == 0 and res.stdout:
            dispatch_tg_text(chat_id, res.stdout)
        else:
            dispatch_tg_text(chat_id, f"⚠️ Сбой аудита: {res.stderr}")
    except Exception as e:
        dispatch_tg_text(chat_id, f"❌ Ошибка вызова аудитора: {e}")


def dispatch_tg_text(chat_id: str, text: str):
    """Прямая отправка уведомления в Telegram API без внешних зависимостей"""
    import urllib.request, json
    token = globals().get("TOKEN") or globals().get("BOT_TOKEN")
    if not token:
        token_file = Path(__file__).resolve().parent / "bot_token.txt"
        if token_file.exists():
            token = token_file.read_text().strip()
    if token:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        try:
            urllib.request.urlopen(req, timeout=10)
        except Exception as err:
            print(f"[!] Ошибка отправки TG: {err}")

from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
from commercial.gateway.bot_adapter import process_bot_input
from modules.a18_core.verification.evidence_gate import EvidenceGate
evidence_gate = EvidenceGate()
import os
import sys
import time
import random
import sqlite3
import requests
import subprocess
import re
import logging
from pathlib import Path

# Загрузка переменных окружения
env_file = Path.home() / "AntiVavilon" / ".control_channel.env"
if env_file.exists():
    for line in env_file.read_text().splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
API_URL = f"https://api.telegram.org/bot{TOKEN}"
DB_PATH = str(Path.home() / "AntiVavilon" / "antivavilon.db")
LEDGER_DB_PATH = str(Path.home() / "AntiVavilon" / "a18_ledger.db")
SYNC_LOG_PATH = str(Path.home() / "AntiVavilon" / "logs" / "sync_errors.log")

WALLET_TRC20 = "TT7xc1UKAKViPbVhCmQLHBCtFAhr3N6THD"
KASPI_PHONE = "+7 778 560 41 42"

session = requests.Session()
# Строгий фильтр: отсекаем любые служебные сообщения и инвойсы от попадания в обработчик
IGNORE_PREFIX_RE = re.compile(r"^(?:[🛡📊🔑✅⚠️📌•🛰🎯⚡️]|\[BOT\]|\[watchdog\]|Команда не распознана\b|Счёт\b|После перевода\b|Оператор проверит\b)")

logging.basicConfig(
    filename=SYNC_LOG_PATH,
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def tg_send(chat_id, text, reply_markup=None):
    if not TOKEN:
        return
    import json
    url = f"{API_URL}/sendMessage"
    
    # Если передан словарь или список, оставляем как есть. 
    # Если строка — парсим в JSON-объект
    markup = reply_markup
    if isinstance(reply_markup, str):
        try:
            markup = json.loads(reply_markup)
        except Exception:
            markup = None

    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }
    if markup:
        payload["reply_markup"] = markup

    try:
        res = session.post(url, json=payload, timeout=10)
        if not res.ok:
            print(f"[API ERR] {res.status_code}: {res.text}", flush=True)
    except Exception as e:
        print(f"[ERR] tg_send: {e}", flush=True)


def handle_start(chat_id):
    welcome_text = (
        "🌟 ДОБРО ПОЖАЛОВАТЬ В СИСТЕМУ ANTIVAVILON 🌟\n\n"
        "Автономный узел суверенной инфраструктуры.\n\n"
        "Доступные команды:\n"
        "• 🛒 Оформить заказ — кнопка ниже\n"
        "• /mykeys — Список ваших активных ключей\n"
        "• /status — Проверка жизнеспособности узла\n"
        "• /kassa — Оборот и аудит узла"
    )
    kb = {
        "keyboard": [
            [{"text": "🛒 Купить ключ 10$"}],
            [{"text": "/mykeys"}, {"text": "/status"}]
        ],
        "resize_keyboard": True
    }
    tg_send(chat_id, welcome_text, reply_markup=kb)

def handle_buy(chat_id):
    order_code = f"AV-{random.randint(1000, 9999)}"
    product_name = "База знаний: Суверенные алгоритмы (10$)"
    amount = 5000.0

    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO orders (chat_id, order_code, product, amount, currency, status) VALUES (?, ?, ?, ?, ?, 'PENDING')",
            (chat_id, order_code, product_name, amount, "KZT")
        )
        conn.commit()

    invoice_text = (
        f"🛒 ОФОРМЛЕНИЕ ЗАКАЗА: {order_code}\n\n"
        f"📦 Товар: База знаний: Суверенные алгоритмы (Лицензия)\n"
        f"💳 Сумма: 5 000 ₸ (или 10 USDT)\n\n"
        f"📌 Реквизиты для оплаты:\n"
        f"• Kaspi: {KASPI_PHONE} (Давыдов С. П.)\n"
        f"• USDT TRC20: {WALLET_TRC20}\n\n"
        f"После перевода отправьте подтверждение командой:\n"
        f"/pay {order_code}\n\n"
        f"Оператор проверит транзакцию и ключ доступа поступит автоматически."
    )
    tg_send(chat_id, invoice_text)

def handle_pay(chat_id, text):
    # Поддержка пломб матрицы Буквицы 0+0=1
    raw = text.strip()
    if raw.startswith("/confirm_") or raw.startswith("/confirm") or raw.startswith("/pay_"):
        seal_cand = raw.split("_", 1)[1] if "_" in raw else (raw.split()[1] if len(raw.split()) > 1 else "")
        if seal_cand:
            from commercial.gateway.bot_adapter import process_bot_input
            if process_bot_input(chat_id, f"/confirm_{seal_cand}", TOKEN, KASPI_PHONE):
                return

    parts = text.strip().split()
    if len(parts) < 2:
        tg_send(chat_id, "Укажите номер счёта. Пример: /pay AV-1234")
        return

    order_code = parts[1].upper()
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, chat_id, product, amount, status FROM orders WHERE order_code = ?",
            (order_code,)
        )
        row = cur.fetchone()

        if not row:
            tg_send(chat_id, f"Счёт {order_code} не найден.")
            return

        order_id, client_chat_id, product, amount, status = row

        if status == "PAID":
            handle_artifacts(chat_id)
            tg_send(chat_id, f"Счёт {order_code} уже закрыт.")
            return

        lic_key = f"AV-KEY-{os.urandom(4).hex().upper()}"
        cur.execute(
            "UPDATE orders SET status = 'PAID', license_key = ?, updated_at = datetime('now') WHERE order_code = ?",
            (lic_key, order_code)
        )
        conn.commit()

        # Dual-Write в a18_ledger.db и audit_log
        if Path(LEDGER_DB_PATH).exists():
            try:
                with sqlite3.connect(LEDGER_DB_PATH) as l_conn:
                    l_cur = l_conn.cursor()
                    l_cur.execute(
                        "INSERT OR IGNORE INTO orders (order_code, status, amount, date) VALUES (?, 'PAID', ?, datetime('now'))",
                        (order_code, amount)
                    )
                    ledger_order_id = l_cur.lastrowid
                    if not ledger_order_id:
                        l_cur.execute("SELECT id FROM orders WHERE order_code = ?", (order_code,))
                        r = l_cur.fetchone()
                        ledger_order_id = r[0] if r else None

                    l_cur.execute(
                        "INSERT INTO audit_log (event_type, target_id, actor, old_value, new_value, comment) VALUES (?, ?, ?, ?, ?, ?)",
                        ("ORDER_PAID", ledger_order_id, "sales_bot", "PENDING", "PAID", f"{order_code} / {lic_key}")
                    )
                    l_conn.commit()
            except Exception as sync_err:
                logging.exception(f"Ledger sync failed for {order_code}: {sync_err}")

    confirm_msg = (
        f"✅ Счёт {order_code} успешно подтверждён!\n\n"
        f"🔑 Ваш ключ доступа:\n{lic_key}\n\n"
        f"Ссылка на материалы: https://t.me/A18_SYSTEMS_bot"
    )
    tg_send(client_chat_id, confirm_msg)

def handle_mykeys(chat_id):
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT product, license_key, updated_at FROM orders WHERE chat_id = ? AND status = 'PAID' AND license_key IS NOT NULL ORDER BY id DESC",
            (chat_id,)
        )
        rows = cur.fetchall()

    if not rows:
        tg_send(chat_id, "У вас пока нет активных лицензионных ключей.")
        return

    msg = "🔑 ВАШИ АКТИВНЫЕ КЛЮЧИ:\n"
    for prod, key, dt in rows:
        msg += f"• {prod}: {key} ({dt})\n"
    tg_send(chat_id, msg)

def create_artifact_order(chat_id, artifact_code):
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("SELECT name, price_kzt FROM artifacts WHERE artifact_code = ?", (artifact_code,))
        row = cur.fetchone()
        if not row:
            tg_send(chat_id, "❌ Артефакт не найден.")
            return
        name, price = row
        order_code = f"ART-{random.randint(1000, 9999)}"
        cur.execute(
            "INSERT INTO orders (order_code, chat_id, product_name, amount, status, created_at, updated_at) VALUES (?, ?, ?, ?, 'PENDING', datetime('now'), datetime('now'))",
            (order_code, chat_id, f"Артефакт {name}", price)
        )
        conn.commit()

    bill_lines = [
        f"🧾 <b>СЧЁТ НА ОПЛАТУ: {order_code}</b>",
        "",
        f"Товар: <b>{name}</b>",
        f"Сумма: <b>{price:,.0f} ₸</b>",
        "Статус: <i>Ожидает оплаты</i>",
        "",
        "<b>Реквизиты Kaspi:</b>",
        f"Номер: <code>{KASPI_PHONE}</code>",
        f"В комментарии укажите: <code>{order_code}</code>",
        "",
        "<i>После перевода подтвердите оплату:</i>",
        f"<code>/pay_{order_code}</code>"
    ]
    tg_send(chat_id, "\n".join(bill_lines))

def handle_artifacts(chat_id):
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cur = conn.cursor()
            cur.execute("SELECT artifact_code, name, price_kzt, bukvica_sum FROM artifacts ORDER BY id DESC LIMIT 5")
            rows = cur.fetchall()
        if not rows:
            tg_send(chat_id, "📦 Артефакты еще не созданы.")
            return

        for code_val, name, price, b_sum in rows:
            card = [
                "📦 <b>СУВЕРЕННЫЙ АРТЕФАКТ (МАТРИЦА 0+0=1):</b>",
                "",
                f"• <b>{name}</b> (Буквица: {b_sum})",
                f"  Код: <code>{code_val}</code>",
                f"  Цена: <b>{price:,.0f} ₸</b>"
            ]
            keyboard = {
                "inline_keyboard": [[
                    {"text": f"💳 Купить за {price:,.0f} ₸", "callback_data": f"buy_art:{code_val}"}
                ]]
            }
            tg_send(chat_id, "\n".join(card), reply_markup=keyboard)
    except Exception as e:
        tg_send(chat_id, f"Ошибка каталога: {e}")

def handle_kassa(chat_id):
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute("SELECT count(*), coalesce(sum(amount), 0) FROM orders WHERE status = 'PAID'")
        count, total = cur.fetchone()

        cur.execute("SELECT order_code, amount, updated_at FROM orders WHERE status = 'PAID' ORDER BY id DESC LIMIT 5")
        rows = cur.fetchall()

    msg = f"📊 ОТЧЁТ КАССЫ ANTIVAVILON\nВсего оплачено заказов: {count}\nСумма оборота: {total:,.2f} ₸\n\nПоследние транзакции:\n"
    for code, amt, dt in rows:
        msg += f"• {code} | {amt:,.0f} ₸ | {dt}\n"
    tg_send(chat_id, msg)

def handle_status(chat_id):
    watchdog_script = Path.home() / "AntiVavilon" / "scripts" / "watchdog.sh"
    report = "Статус сторожа недоступен"
    if watchdog_script.exists():
        try:
            res = subprocess.run(["bash", str(watchdog_script)], capture_output=True, text=True, timeout=10)
            report = res.stdout.strip() or res.stderr.strip()
        except Exception as e:
            report = f"Ошибка watchdog: {e}"
    tg_send(chat_id, f"🛡️ СТАТУС УЗЛА ANTIVAVILON\n{report}")


def main():
    print("[*] AntiVavilon Monolith Poller started...", flush=True)
    
    pid_file = Path.home() / "AntiVavilon" / "data" / "telegram_poller.pid"
    pid_file.parent.mkdir(parents=True, exist_ok=True)
    pid_file.write_text(str(os.getpid()))

    # Пропуск всех старых сообщений при холодном старте
    offset = 0
    try:
        init_res = session.get(f"{API_URL}/getUpdates", params={"offset": -1}, timeout=10).json()
        if init_res.get("result"):
            offset = init_res["result"][-1]["update_id"] + 1
    except Exception:
        pass

    while True:
        try:
            res = session.get(f"{API_URL}/getUpdates", params={"offset": offset, "timeout": 20}, timeout=25)
            if res.status_code == 200:
                data = res.json()
                for update in data.get("result", []):
                    offset = update["update_id"] + 1
                    if "callback_query" in update:
                        cb = update["callback_query"]
                        cb_id = cb["id"]
                        cb_data = cb.get("data", "")
                        from_user = cb["from"]["id"]
                        
                        # Подтверждаем получение клика в Telegram
                        try:
                            session.post(f"{API_URL}/answerCallbackQuery", json={"callback_query_id": cb_id}, timeout=5)
                        except Exception:
                            pass

                        if cb_data.startswith("buy_art:"):
                            art_code = cb_data.split(":", 1)[1]
                            create_artifact_order(from_user, art_code)
                        continue

                    if "message" in update:
                        msg = update["message"]
                        txt = msg.get("text", "").strip()
                        cid = msg["chat"]["id"]

                        if not txt or IGNORE_PREFIX_RE.match(txt):
                            continue

                        print(f"[BOT] Valid cmd from {cid}: {txt}", flush=True)

                        if txt.startswith("/start"):
                            handle_start(cid)
                        elif "Купить ключ" in txt or txt.startswith("/buy"):
                            handle_buy(cid)
                        elif "купить" in txt.lower() or txt.startswith("🛒"):
                            handle_buy(cid)
                        elif txt.startswith("/pay") or txt.startswith("/confirm"):
                            handle_pay(cid, txt)
                        elif txt.startswith("/mykeys"):
                            handle_mykeys(cid)
                        elif txt.startswith("/status"):
                            handle_status(cid)
                        elif txt.startswith("/kassa"):
                            handle_kassa(cid)
                        elif txt.startswith("/artifacts") or txt.startswith("/catalog"):
                            handle_artifacts(cid)
                        elif txt.startswith("/audit") or txt.startswith("/аудит"):
                            run_b2b_audit(cid, txt)
                        else:
                            if not process_bot_input(cid, txt, TOKEN, KASPI_PHONE):
                                tg_send(cid, "Команда не распознана. Доступно:\n/start — Главное меню\n/status — Статус узла\n/mykeys — Мои ключи\n/kassa — Касса\n/artifacts — Каталог артефактов\n\n💡 Отправьте ваше имя (например: Сергей) для выпуска паспорта артефакта.")
            time.sleep(0.5)
        except Exception as e:
            time.sleep(3)

if __name__ == "__main__":
    main()


def confirm_and_issue_certificate(order_id, chat_id):
    """Мгновенное закрытие сделки и выдача артефакта"""
    import sqlite3, subprocess
    db_path = Path.home() / "AntiVavilon" / "antivavilon.db"
    
    with sqlite3.connect(db_path) as conn:
        conn.execute("UPDATE commercial_artifacts SET status = 'PAID' WHERE id = ?", (order_id,))
        conn.commit()
    
    # Генерация сертификата
    cert_script = Path.home() / "AntiVavilon" / "commercial" / "gateway" / "generate_certificate.py"
    if cert_script.exists():
        subprocess.run(["python3", str(cert_script), str(order_id)], check=False)
    
    print(f"[✔] Сделка #{order_id} переведена в PAID, сертификат сгенерирован.")
    return True



def handle_payment_confirmation(chat_id, order_id):
    """Суверенное закрытие сделки 0+0=1 и выдача артефакта"""
    import sqlite3, os, urllib.request, json
    from pathlib import Path
    
    db_path = Path.home() / "AntiVavilon" / "antivavilon.db"
    
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        order = cur.execute("SELECT * FROM commercial_artifacts WHERE id = ?", (order_id,)).fetchone()
        
        if not order:
            return "[-] Ордер не найден."
            
        if order["status"] == "PAID":
            return "[*] Этот ордер уже оплачен и запечатан."
            
        cur.execute("UPDATE commercial_artifacts SET status = 'PAID' WHERE id = ?", (order_id,))
        conn.commit()
        
    print(f"[✔] Ордер #{order_id} ({order['client']}) переведен в PAID.")
    
    # Генерация SVG сертификата
    cert_dir = Path.home() / "AntiVavilon" / "data" / "certificates"
    cert_dir.mkdir(parents=True, exist_ok=True)
    # Автоматический вызов расширенного генератора славянской матрицы A18
    import subprocess
    subprocess.run(["python3", "commercial/gateway/generate_certificate.py", str(order_id)], check=False)
    cert_path = cert_dir / f"sovereign_cert_{order_id}.svg"
    if not cert_path.exists():
        cert_path = cert_dir / f"certificate_order_{order_id}.svg"
    
    svg_content = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600" width="100%" height="100%">\n'
        '  <rect width="800" height="600" fill="#0d1117" rx="15"/>\n'
        '  <rect x="20" y="20" width="760" height="560" fill="none" stroke="#d4af37" stroke-width="3" rx="10"/>\n'
        '  <text x="400" y="100" font-family="monospace" font-size="28" fill="#d4af37" text-anchor="middle" font-weight="bold">СЕРТИФИКАТ СУВЕРЕННОГО АРТЕФАКТА</text>\n'
        '  <text x="400" y="150" font-family="monospace" font-size="18" fill="#58a6ff" text-anchor="middle">Матрица A18 | Алгоритм 0+0=1</text>\n'
        '  <line x1="100" y1="180" x2="700" y2="180" stroke="#30363d" stroke-width="2"/>\n'
        f'  <text x="150" y="240" font-family="monospace" font-size="20" fill="#c9d1d9">Владелец: {order["client"]}</text>\n'
        f'  <text x="150" y="290" font-family="monospace" font-size="20" fill="#c9d1d9">Номинал: {order["price"]} KZT</text>\n'
        '  <text x="150" y="340" font-family="monospace" font-size="20" fill="#c9d1d9">Статус: ЗАПЕЧАТАНО (PAID)</text>\n'
        f'  <text x="150" y="390" font-family="monospace" font-size="16" fill="#8b949e">Пломба: {order["seal"]}</text>\n'
        '  <rect x="520" y="380" width="180" height="120" fill="none" stroke="#238636" stroke-width="2" rx="6"/>\n'
        '  <text x="610" y="445" font-family="monospace" font-size="16" fill="#238636" text-anchor="middle" font-weight="bold">КАЗНА A18</text>\n'
        '  <text x="610" y="475" font-family="monospace" font-size="12" fill="#238636" text-anchor="middle">АКТИВИРОВАНО</text>\n'
        '  <text x="400" y="540" font-family="monospace" font-size="14" fill="#8b949e" text-anchor="middle">Автономный узел Kostanay Core | Славянская мера счета</text>\n'
        '</svg>'
    )
    cert_path.write_text(svg_content, encoding="utf-8")
    
    # Отправка через Telegram API (если указан chat_id и токен)
    token = globals().get("TOKEN")
    if not token or not chat_id or str(chat_id) == "0":
        return f"[✔] Сертификат сгенерирован локально: {cert_path.name}"
        
    try:
        boundary = "----A18CertBoundaryFixed"
        crlf = b"\r\n"
        body = bytearray()
        
        # chat_id
        body.extend(b"--" + boundary.encode() + crlf)
        body.extend(b'Content-Disposition: form-data; name="chat_id"' + crlf + crlf)
        body.extend(str(chat_id).encode() + crlf)
        
        # caption
        caption = f"🏛 Артефакт запечатан!\nОрдер #{order_id} подтвержден.\nКазна: +{order['price']} KZT\nПломба: {order['seal']}"
        body.extend(b"--" + boundary.encode() + crlf)
        body.extend(b'Content-Disposition: form-data; name="caption"' + crlf + crlf)
        body.extend(caption.encode("utf-8") + crlf)
        
        # document
        body.extend(b"--" + boundary.encode() + crlf)
        body.extend(f'Content-Disposition: form-data; name="document"; filename="certificate_{order_id}.svg"'.encode() + crlf)
        body.extend(b'Content-Type: image/svg+xml' + crlf + crlf)
        body.extend(cert_path.read_bytes() + crlf)
        body.extend(b"--" + boundary.encode() + b"--" + crlf)
        
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendDocument",
            data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            pass
        return "[✔] Сертификат успешно отправлен в Telegram."
    except Exception as e:
        return f"[!] Файл сгенерирован, ошибка отправки в TG: {e}"

def order_ladomir_artifact(chat_id: str, client_name: str = "Сергей Петрович"):
    """Создает ордер на артефакт ЛАДОМИР через matrix_core и выставляет счет"""
    import sqlite3
    from commercial.gateway.matrix_core import issue_artifact_invoice
    
    invoice = issue_artifact_invoice("LADOMIR", client_name)
    db_path = Path(__file__).resolve().parent / "antivavilon.db"
    
    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO commercial_artifacts (client, price, status, seal, created_at)
            VALUES (?, ?, 'ISSUED_UNPAID', ?, datetime('now'))
        """, (f"{invoice['artifact']} ({invoice['client']})", invoice["price"], invoice["seal"]))
        order_id = cur.lastrowid
        conn.commit()
        
    lines = [
        f"📦 *СЧЕТ НА ОПЛАТУ АРТЕФАКТА #{order_id}*",
        "━━━━━━━━━━━━━━━━━━━━",
        f"• Артефакт: *{invoice['artifact']}*",
        f"• Артикул: `{invoice['code']}`",
        f"• Мера Буквицы: *{invoice['bukvitsa']}*",
        f"• Сумма к оплате: *{invoice['price']:,} KZT*",
        f"• Заказчик: *{invoice['client']}*",
        f"• Пломба матрицы: `{invoice['seal']}`",
        "━━━━━━━━━━━━━━━━━━━━",
        "💳 *Kaspi / Реквизиты:* +7 705 XXX XX XX",
        f"После перевода подтвердите ордер: `/confirm_{order_id}`"
    ]
    msg = "\n".join(lines)
    dispatch_tg_text(chat_id, msg)
    return order_id




def order_ai_factory_artifact(chat_id: str, client_name: str = "B2B Партнер"):
    """Создает ордер на B2B-комплекс AI-ФАБРИКА и выставляет суверенный счет"""
    import sqlite3
    from commercial.gateway.matrix_core import issue_artifact_invoice
    
    invoice = issue_artifact_invoice("AI_FACTORY", client_name)
    db_path = Path(__file__).resolve().parent / "antivavilon.db"
    
    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO commercial_artifacts (client, price, status, seal, created_at)
            VALUES (?, ?, 'ISSUED_UNPAID', ?, datetime('now'))
        """, (f"{invoice['artifact']} ({invoice['client']})", invoice["price"], invoice["seal"]))
        order_id = cur.lastrowid
        conn.commit()
        
    lines = [
        f"🏭 *КОММЕРЧЕСКИЙ ОФФЕР: {invoice['artifact']}*",
        "━━━━━━━━━━━━━━━━━━━━",
        "• *Состав контура:*",
        "  └ AI-Аудитор воронок и сайтов",
        "  └ AI-Контент-Завод по крону",
        "  └ Автономный TG-шлюз с WAL-реестром",
        f"• Артикул: `{invoice['code']}`",
        f"• Мера Буквицы: *{invoice['bukvitsa']}*",
        f"• Стоимость внедрения: *{invoice['price']:,} KZT*",
        f"• Пломба матрицы: `{invoice['seal']}`",
        "━━━━━━━━━━━━━━━━━━━━",
        "💳 *Kaspi / Реквизиты:* +7 705 XXX XX XX",
        f"Для активации и выдачи Родовой Грамоты: `/confirm_{order_id}`"
    ]
    msg = "\n".join(lines)
    dispatch_tg_text(chat_id, msg)
    return order_id
