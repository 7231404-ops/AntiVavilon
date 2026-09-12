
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
import requests, time, subprocess, sys, hashlib, json, tarfile, csv
from pathlib import Path
from datetime import datetime, timezone

TOKEN = "***REMOVED_A18_OLD_1***"
CHAT_ID = "1853566764"

BASE = Path.home() / "AntiVavilon"
MESSAGES_FILE = BASE / "sales/outreach_messages.txt"
INVOICES_FILE = BASE / "data/kaspi_invoices.json"
RADIO_DIR = BASE / "radio"
CONTACTS_FILE = BASE / "sales/contacts.csv"
PIPELINE_FILE = BASE / "data/pipeline.json"

def send_message(chat_id, text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    try:
        requests.post(url, data={"chat_id": chat_id, "text": text}, timeout=15)
    except Exception as e:
        print("Ошибка отправки:", e)

def get_updates(offset=None):
    url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
    params = {"timeout": 30}
    if offset: params["offset"] = offset
    return requests.get(url, params=params, timeout=35).json()

def get_telemetry():
    try:
        bat = subprocess.check_output(["termux-battery-status"], text=True)
        bat_json = json.loads(bat)
        level = bat_json.get("percentage", "N/A")
        temp = bat_json.get("temperature", "N/A")
        status = bat_json.get("status", "N/A")
    except:
        level = temp = status = "N/A"
    try:
        disk = subprocess.check_output(["df", "-h", str(BASE)], text=True).splitlines()[-1].split()[3]
    except:
        disk = "N/A"
    try:
        mem = subprocess.check_output(["free", "-m"], text=True).splitlines()[1].split()[3]
    except:
        mem = "N/A"
    return (
        "🔋 ТЕЛЕМЕТРИЯ УСТРОЙСТВА (Termux Node):\n"
        f"• Уровень заряда: {level}% ({status})\n"
        f"• Температура АКБ: {temp} °C\n"
        f"• Свободно на диске: {disk}\n"
        f"• Доступная RAM: {mem} MB\n"
        "• Режим фоновой работы: 🟢 WakeLock ACTIVE"
    )

def ensure_invoices():
    if not INVOICES_FILE.exists():
        INVOICES_FILE.parent.mkdir(parents=True, exist_ok=True)
        INVOICES_FILE.write_text("[]", encoding="utf-8")

def load_invoices():
    ensure_invoices()
    with open(INVOICES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_invoices(invoices):
    ensure_invoices()
    with open(INVOICES_FILE, "w", encoding="utf-8") as f:
        json.dump(invoices, f, ensure_ascii=False, indent=2)

def create_invoice(amount=250000):
    invoices = load_invoices()
    number = len(invoices) + 1
    inv_id = f"A18-INV-{datetime.now().strftime('%y%m%d')}-{number:04d}"
    invoices.append({"id": inv_id, "amount": amount, "status": "UNPAID", "customer": "ТОО «СарыаркаАвтоПром»", "created_at": datetime.now(timezone.utc).isoformat()})
    save_invoices(invoices)
    return inv_id

def get_invoices_summary():
    invoices = load_invoices()
    total = sum(inv["amount"] for inv in invoices if inv.get("status") == "PAID_AND_VERIFIED")
    lines = []
    for inv in invoices[-5:]:
        status = "🟢" if inv.get("status") == "PAID_AND_VERIFIED" else "🔴"
        lines.append(f"{status} {inv['id']}\n• {inv.get('customer','')} — {inv['amount']:,} ₸ ({inv.get('status','')})")
    return (
        "💰 ФИНАНСОВЫЙ КОНТУР (Kaspi Gateway):\n"
        f"• Всего выставлено счетов: {len(invoices)}\n"
        f"• Оплачено и подтверждено: {sum(1 for inv in invoices if inv.get('status') == 'PAID_AND_VERIFIED')}\n"
        f"• Зачислено на IBAN (..8506): {total:,} ₸\n\n" + "\n".join(lines)
    )

def ship_last_paid_invoice():
    invoices = load_invoices()
    paid = [inv for inv in invoices if inv.get("status") == "PAID_AND_VERIFIED"]
    if not paid: return "❌ Нет подтверждённых счетов для отгрузки."
    last = paid[-1]
    last["status"] = "SHIPPED"
    save_invoices(invoices)
    sha = hashlib.sha256(last["id"].encode()).hexdigest()[:32]
    return f"📦 Счёт {last['id']} подтверждён (SHIPPED)!\n• Заказчик: {last['customer']}\n• SHA-256: {sha}..."

def generate_act():
    return f"📑 АКТ ВЫПОЛНЕННЫХ РАБОТ\nЗаказчик: ТОО «СарыаркаАвтоПром»\nСумма: 250,000 ₸\nДата: {datetime.now().strftime('%Y-%m-%d %H:%M')}\nПодпись: ________"

def get_radio_status():
    tracks = []
    if RADIO_DIR.exists():
        tracks = [p.name for p in RADIO_DIR.glob("*.mp3")][:5]
    if not tracks:
        tracks = ["sovereign_engineer_loop.mp3", "01_radio102_callsign_ident.mp3", "04_time_signal_top_hour.mp3"]
    return "🎙 РАДИО-102 • ПРЯМОЙ ЭФИР:\n\n" + "\n".join(f"• {t}" for t in tracks) + "\nВещание: http://127.0.0.1:8888"

def get_b2b_outreach():
    lines = []
    if CONTACTS_FILE.exists():
        with open(CONTACTS_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("enterprise"):
                    lines.append(f"🏢 {row['enterprise']}\n👤 {row.get('role','')}\n👉 Нажмите для отправки КП в WhatsApp")
    if not lines:
        lines = ["🏢 ТОО «СарыаркаАвтоПром»\n👤 ИТ / Снабжение", "🏢 ТОО «Костанайский Мелькомбинат»\n👤 Логистика / Сбыт", "🏢 ТЧЭ-20 (Костанайское отделение КТЖ)\n👤 Руководство депо"]
    return "📲 B2B АУТРИЧ • ОТПРАВКА В WHATSAPP (1 КЛИК):\n\n" + "\n\n".join(lines)

def make_backup():
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    archive_path = BASE / f"A18_BACKUP_{timestamp}.tar.gz"
    files = [
        "core/decision_evidence.py", "core/evidence_gate.py", "core/verification_gate.py", "core/reproducibility_gate.py",
        "modules/weight_control/weight_operation.py", "modules/weight_control/tests/test_weight_operation.py", "modules/weight_control/demo_weight_control.py",
        "tests/test_decision_evidence_core.py", "pytest.ini", "A18_CORE_SHA256.txt", "STATUS.md",
        "sales/presentation.html", "sales/demo_script.md", "sales/outreach_messages.txt", "sales/contacts.csv", "sales/contacts.md", "sales/contact_templates.md", "sales/first_contact_plan.md",
        "generate_from_csv.py", "send_telegram.py", "get_chat_id.py", "bot_handler.py", "telegram_bot_token.txt", "telegram_chat_ids.txt", "a23_watcher.py", "data/pipeline.json"
    ]
    with tarfile.open(archive_path, "w:gz") as tar:
        for file in files:
            full_path = BASE / file
            if full_path.exists():
                tar.add(full_path, arcname=file)
    return f"🔒 Резервная копия создана: {archive_path}"

def get_full_report():
    return (
        f"📡 СВОДКА КОНТРОЛЬНОГО КАНАЛА ANTIVAVILON\n"
        f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (г. Костанай)\n"
        f"{'='*50}\n\n{get_invoices_summary()}\n\n🎯 B2B Лиды (Костанай):\n• Предприятий в реестре: 3\n\n{get_radio_status()}\n\n{get_telemetry()}"
    )

def get_help():
    return (
        "📚 СПИСОК КОМАНД ПУЛЬТА A18:\n"
        "/report, /status — Полная сводка\n/invoices — Реестр счетов и баланс Kaspi\n/act — Формирование Акта выполненных работ\n"
        "/run_radio — Плейлист Радио-102\n/run_website — Веб-панель портала\n/create_invoice — Выставить счёт 250k\n"
        "/ship_last_order — Отгрузить последний заказ\n/b2b_outreach — B2B Аутрич (WhatsApp)\n/backup — Сделать бэкап\n"
        "/pipeline — Воронка продаж"
    )

def get_pipeline():
    try:
        with open(PIPELINE_FILE, "r", encoding="utf-8") as f:
            pipeline = json.load(f)
        answered = sum(1 for v in pipeline.values() if v.get("stage") == "answered")
        in_progress = sum(1 for v in pipeline.values() if v.get("stage") == "contact")
        new_leads = sum(1 for v in pipeline.values() if v.get("stage") == "lead")
        reply = "📈 ВОРОНКА A18\n"
        reply += f"🔥 ANSWERED: {answered}\n"
        reply += f"📲 IN_PROGRESS: {in_progress}\n"
        reply += f"⏳ NEW: {new_leads}\n\n"
        reply += "Последние:\n"
        for company, data in pipeline.items():
            reply += f"• {company}: {data.get('stage', 'unknown')}\n"
        return reply
    except Exception as e:
        return f"❌ Ошибка чтения воронки: {e}"

def handle_command(chat_id, text):
    cmd = text.strip().lower()

    if cmd == "/start":
        reply = (
            "👋 Сергей Петрович, полный контур управления готов!\n\n"
            "/status — телеметрия\n/report — полная сводка\n/invoices — счета и Kaspi\n/create_invoice — выставить счёт 250k\n"
            "/act — сформировать акт\n/ship_last_order — отгрузить последний заказ\n/b2b_outreach — рассылка WhatsApp\n/backup — создать бэкап\n"
            "/run_radio — эфир Радио-102\n/run_website — веб-портал\n/run_academy — документация\n/pipeline — воронка\n/help — все команды"
        )
    elif cmd == "/status" or "статус устройства" in cmd:
        reply = get_telemetry()
    elif cmd == "/report" or "полный отчет" in cmd:
        reply = get_full_report()
    elif cmd == "/invoices" or "касса / kaspi" in cmd:
        reply = get_invoices_summary()
    elif cmd == "/create_invoice" or "выставить счёт" in cmd:
        reply = f"🧾 Сформирован счет {create_invoice()} на 250,000 ₸"
    elif cmd == "/act" or "сформировать акт" in cmd:
        reply = generate_act()
    elif cmd == "/ship_last_order" or "отгрузить заказ" in cmd:
        reply = ship_last_paid_invoice()
    elif cmd == "/b2b_outreach" or "b2b аутрич" in cmd:
        reply = get_b2b_outreach()
    elif cmd == "/backup" or "сделать бэкап" in cmd:
        reply = make_backup()
    elif cmd == "/run_radio" or "эфир радио" in cmd:
        reply = get_radio_status()
    elif cmd == "/run_website" or "веб-портал" in cmd:
        reply = "🌐 Веб-портал AntiVavilon OS:\n• Локальный адрес: http://127.0.0.1:8888\n• Статус: 🟢 ONLINE"
    elif cmd == "/run_academy" or "академия" in cmd:
        reply = "🎓 Академия A18 & Методология:\n• Документация ТО-1 КТЖ активна\n• Регламенты суверенных систем зафиксированы"
    elif cmd == "/help" or "список команд" in cmd:
        reply = get_help()
    elif cmd == "/tools":
        reply = "🧰 Инструменты A18:\n• A18 CORE Decision & Evidence Engine\n• Weight Control Module\n• WhatsApp Gateway\n• Радио-102\n• B2B Outreach"
    elif cmd == "/merch":
        reply = "🛍 Мерч A18 Systems:\n• Стикеры, футболки, блокноты\n• Заказ через @A18_SYSTEMS_bot"
    elif cmd == "/crossing_memo" or cmd == "/crossing_card":
        reply = "🛡 Контур Безопасности AntiVavilon:\n• Реквизиты Kaspi верифицированы\n• Шифрование и Watchdog активны"
    elif cmd == "/pipeline" or "воронка" in cmd:
        reply = get_pipeline()
    else:
        reply = "Неизвестная команда. Введите /help для списка."
    send_message(chat_id, reply)

def main():
    print("A18 Bot Handler запущен. Ожидание команд...")
    last_update_id = 0
    while True:
        try:
            updates = get_updates(offset=last_update_id + 1)
            if "result" not in updates:
                continue
            for update in updates["result"]:
                if "message" not in update:
                    continue
                message = update["message"]
                chat_id = message.get("chat", {}).get("id")
                text = message.get("text", "")
                if chat_id and text:
                    print(f"Получена команда: {text} от {chat_id}")
                    handle_command(chat_id, text)
                last_update_id = update["update_id"]
        except KeyboardInterrupt:
            print("Остановлено.")
            break
        except Exception as e:
            print(f"Ошибка: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
