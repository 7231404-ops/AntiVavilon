import os
import html
import sqlite3
import hashlib
from datetime import datetime

BASE_DIR = os.path.expanduser("~/AntiVavilon")
ACTS_DIR = os.path.join(BASE_DIR, "docs/acts")
DB_PATH = os.path.join(BASE_DIR, "a18_docflow.db")
LOG_PATH = os.path.join(BASE_DIR, "logs/payment_gate.log")
os.makedirs(ACTS_DIR, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "logs"), exist_ok=True)

def load_required_env() -> dict:
    env_path = os.path.join(BASE_DIR, ".env")
    env = {}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                if "=" in line and not line.startswith("#"):
                    k, v = line.strip().split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    
    required = ["BENEFICIARY_NAME", "BENEFICIARY_IIN", "BENEFICIARY_IBAN", "BENEFICIARY_BANK"]
    missing = [r for r in required if not env.get(r)]
    if missing:
        raise EnvironmentError(f"CRITICAL: Missing billing variables in .env: {missing}")
    return env

ACT_TEMPLATE = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <title>Акт приёма-передачи № {act_num}</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #0f111a; color: #e0e6ed; margin: 0; padding: 25px; }}
        .act-card {{ max-width: 700px; margin: auto; background: #181b29; border: 1px solid #2d334d; border-radius: 14px; padding: 35px; box-shadow: 0 15px 40px rgba(0,0,0,0.6); }}
        .act-title {{ font-size: 18px; font-weight: bold; color: #64b5f6; text-align: center; margin-bottom: 20px; text-transform: uppercase; }}
        .meta {{ font-size: 13px; color: #90a4ae; margin-bottom: 20px; display: flex; justify-content: space-between; border-bottom: 1px solid #262b42; padding-bottom: 10px; }}
        .table-box {{ width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 13px; }}
        .table-box th {{ background: #202538; color: #80d8ff; padding: 10px; border: 1px solid #2d334d; text-align: left; }}
        .table-box td {{ padding: 10px; border: 1px solid #2d334d; }}
        .seal-box {{ margin-top: 30px; border: 1px dashed #00e676; border-radius: 8px; padding: 15px; background: #101f1c; }}
        .seal-title {{ color: #00e676; font-weight: bold; font-size: 13px; }}
        .seal-hash {{ font-family: monospace; font-size: 11px; color: #80cbc4; word-break: break-all; margin-top: 5px; }}
    </style>
</head>
<body>
    <div class="act-card">
        <div class="act-title">Акт приёма-передачи выполненных работ (A18 Evidence Receipt)</div>
        <div class="meta">
            <div>Номер: <b>{act_num}</b></div>
            <div>Дата: <b>{date}</b></div>
            <div>г. Костанай</div>
        </div>
        
        <p style="font-size:13px; line-height:1.6;">
            <b>Исполнитель:</b> {beneficiary} (ИИН: {iin})<br>
            <b>Заказчик:</b> {client}<br>
            <b>Основание:</b> Счёт на оплату № {inv_num} (Статус: <b>PAID_AND_VERIFIED</b>)
        </p>

        <table class="table-box">
            <thead>
                <tr>
                    <th>№</th>
                    <th>Наименование работ / услуг</th>
                    <th>Сумма (₸)</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>1</td>
                    <td>{purpose}</td>
                    <td><b>{amount:,} ₸</b></td>
                </tr>
            </tbody>
        </table>

        <p style="font-size:13px;">Итого оплачено: <b>{amount:,} тенге</b> (без НДС). Обязательства исполнены в полном объёме.</p>

        <div class="seal-box">
            <div class="seal-title">🔐 ВНУТРЕННИЙ КРИПТОГРАФИЧЕСКИЙ ПРОТОКОЛ (EVIDENCE RECEIPT):</div>
            <div class="seal-hash">SHA-256: {proof_hash}</div>
            <div style="font-size:11px; color:#90a4ae; margin-top:4px;">Расчётный счёт: {bank} / IBAN {iban}</div>
        </div>
    </div>
</body>
</html>
"""

def ensure_invoices_schema(conn: sqlite3.Connection):
    """Гарантированное создание таблицы и миграция схемы."""
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_num TEXT UNIQUE NOT NULL,
            counterparty TEXT NOT NULL,
            amount_kzt INTEGER NOT NULL,
            purpose TEXT NOT NULL,
            status TEXT DEFAULT 'UNPAID',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            paid_at TIMESTAMP,
            transaction_ref TEXT
        )
    """)
    c.execute("PRAGMA table_info(invoices)")
    cols = [col[1] for col in c.fetchall()]
    if "status" not in cols:
        c.execute("ALTER TABLE invoices ADD COLUMN status TEXT DEFAULT 'UNPAID'")
    if "counterparty" not in cols:
        c.execute("ALTER TABLE invoices ADD COLUMN counterparty TEXT")
    conn.commit()

def generate_act_on_payment(inv_num: str) -> str | None:
    """Генерация акта строго после подтверждения оплаты с логированием ошибок."""
    try:
        env = load_required_env()
    except EnvironmentError as e:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now()}] ⚠️ Ошибка генерации акта для {inv_num}: {e}\n")
        return None

    with sqlite3.connect(DB_PATH) as conn:
        ensure_invoices_schema(conn)
        c = conn.cursor()
        c.execute("SELECT counterparty, amount_kzt, purpose, status FROM invoices WHERE invoice_num = ?", (inv_num,))
        row = c.fetchone()

    if not row:
        return None

    raw_client, raw_amount, raw_purpose, status = row

    if status != "PAID_AND_VERIFIED":
        return None

    try:
        amount = int(float(raw_amount))
    except (ValueError, TypeError) as e:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now()}] ❌ Ошибка парсинга суммы {raw_amount}: {e}\n")
        return None

    client = html.escape(str(raw_client or "Заказчик"))
    purpose = html.escape(str(raw_purpose or "Услуги A18 Systems"))

    now = datetime.now()
    act_num = f"A18-ACT-{now.strftime('%y%m%d')}-{now.strftime('%H%M%S')[-4:]}"
    date_str = now.strftime("%d.%m.%Y")

    raw_payload = f"{act_num}|{inv_num}|{client}|{amount}|{date_str}"
    proof_hash = hashlib.sha256(raw_payload.encode('utf-8')).hexdigest()

    html_content = ACT_TEMPLATE.format(
        act_num=act_num,
        date=date_str,
        beneficiary=html.escape(env["BENEFICIARY_NAME"]),
        iin=html.escape(env["BENEFICIARY_IIN"]),
        bank=html.escape(env["BENEFICIARY_BANK"]),
        iban=html.escape(env["BENEFICIARY_IBAN"]),
        client=client,
        inv_num=html.escape(str(inv_num)),
        purpose=purpose,
        amount=amount,
        proof_hash=proof_hash
    )

    out_file = os.path.join(ACTS_DIR, f"{act_num}.html")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(html_content)

    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now()}] ✅ Успешно сформирован Evidence Receipt: {act_num} для счёта {inv_num}\n")
        
    return out_file
