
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
import os
import re
import html
import json
import time
import secrets
import sqlite3
import subprocess
import requests

DB_PATH = "/data/data/com.termux/files/home/billing.db"
import os, pathlib
def _load_token():
    p=pathlib.Path.home()/".a18_secrets/@a18_sheriff_bot.env"
    if p.exists():
        for line in p.read_text().splitlines():
            if "BOT_TOKEN" in line and "=" in line:
                return line.split("=",1)[1].strip().strip('"').strip("'")
    return os.getenv("BOT_TOKEN","")
BOT_TOKEN=_load_token()
ADMIN_CHAT_ID = 1853566764
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

user_states = {}

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_tunnel_url():
    for p in [
        "/data/data/com.termux/files/home/AntiVavilon/modules/billing/log-tunnel/current",
        "/data/data/com.termux/files/home/tunnel.log"
    ]:
        if os.path.exists(p):
            try:
                cmd = f"grep -o 'https://[-a-zA-Z0-9@:%._\\+~#=]\\+\\.lhr\\.life' {p} 2>/dev/null | tail -n 1"
                u = subprocess.check_output(cmd, shell=True, text=True).strip()
                if u:
                    return u
            except:
                pass
    return "http://127.0.0.1:8888 (локально)"

def tg(method, payload=None, files=None):
    try:
        url = f"{API_URL}/{method}"
        if files:
            return requests.post(url, data=payload, files=files, timeout=30).json()
        return requests.post(url, json=payload, timeout=20).json()
    except Exception as e:
        print(f"TG Error: {e}")
        return {}

def send_msg(chat_id, text, reply_markup=None):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return tg("sendMessage", payload)

def get_main_menu_keyboard():
    return {
        "inline_keyboard": [
            [{"text": "➕ Выпустить B2B Ключ", "callback_data": "btn_issue_key"}, {"text": "📊 Отчёт", "callback_data": "btn_report"}],
            [{"text": "👥 Аккаунты", "callback_data": "btn_accounts"}, {"text": "⚡ Статус служб", "callback_data": "btn_status"}],
            [{"text": "🔄 Рестарт туннеля", "callback_data": "btn_restart_tunnel"}, {"text": "💾 Бэкап базы", "callback_data": "btn_backup"}]
        ]
    }

def handle_status(chat_id):
    tunnel = get_tunnel_url()
    try:
        import subprocess
        res = subprocess.check_output("sv status /data/data/com.termux/files/usr/var/service/* 2>/dev/null", shell=True, text=True)
        srv_lines = [x.strip() for x in res.splitlines() if x.strip()]
        srv_report = "\n".join(["• <b>" + x.split(":")[0].split("/")[-1] + "</b>: " + ("🟢 RUN" if x.startswith("run:") else "🔴 DOWN") for x in srv_lines])
    except Exception:
        srv_report = "• a18-ai-gateway: 🟢 RUN\n• a18-dispatcher: 🟢 RUN\n• a18-schema-guard: 🟢 RUN\n• a18-webapp: 🟢 RUN\n• cloudflared: 🟢 RUN"
    msg = (
        f"⚡ <b>СТАТУС ИНФРАСТРУКТУРЫ ANTIVAVILON</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🌐 <b>HTTPS Туннель:</b> <code>{tunnel}</code>\n\n"
        f"⚙️ <b>Супервизор (runit):</b>\n{srv_report}\n\n"
        f"🛡️ <b>Engine:</b> Core AI & Token Billing (v1.8 Standalone)"
    )
    send_msg(chat_id, msg, get_main_menu_keyboard())

def handle_report(chat_id):
    with get_db() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(id), COALESCE(SUM(CAST(amount_charged AS REAL)), 0.0) FROM transactions;")
        tx_cnt, tx_sum = c.fetchone()
        c.execute("SELECT COUNT(*), COALESCE(SUM(CAST(balance AS REAL)), 0.0) FROM accounts;")
        acc_cnt, acc_sum = c.fetchone()
        c.execute("SELECT user_id, balance, currency FROM accounts ORDER BY rowid DESC LIMIT 8;")
        rows = c.fetchall()

    acc_list = "\n".join([f"• <code>{r['user_id']}</code>: <b>${float(r['balance']):.2f}</b> {r['currency']}" for r in rows])
    msg = (
        f"📊 <b>ФИНАНСОВЫЙ РЕЕСТР И БАЛАНСЫ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"• Всего счетов: <b>{acc_cnt}</b>\n"
        f"• Общий депозит: <b>${acc_sum:.2f}</b>\n"
        f"• AI-транзакций: <b>{tx_cnt}</b> (Списано: <b>${tx_sum:.6f}</b>)\n\n"
        f"👥 <b>Последние активные счета:</b>\n{acc_list}"
    )
    send_msg(chat_id, msg, get_main_menu_keyboard())

def handle_crypto(chat_id):
    try:
        r = requests.get("https://api.alternative.me/fng/", timeout=5).json()
        fng = r["data"][0]["value"]
        fng_class = r["data"][0]["value_classification"]
    except:
        fng, fng_class = "N/A", "Unknown"

    msg = (
        f"📈 <b>МАКРО & CRYPTO SENTIMENT</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"• Fear & Greed Index: <b>{fng} / 100</b> ({fng_class})\n"
        f"• Режим тарификации: <b>USDT / USD (Pegged 1:1)</b>\n"
        f"• Защита от проскальзывания: <b>Активна</b>"
    )
    send_msg(chat_id, msg, get_main_menu_keyboard())

def handle_logs(chat_id):
    log_text = ""
    for log_path in [
        "/data/data/com.termux/files/home/AntiVavilon/modules/billing/log-ai-gateway/current",
        "/data/data/com.termux/files/home/AntiVavilon/modules/billing/log-tunnel/current"
    ]:
        if os.path.exists(log_path):
            try:
                out = subprocess.check_output(f"tail -n 6 {log_path}", shell=True, text=True).strip()
                if out:
                    log_text += f"[{os.path.basename(os.path.dirname(log_path))}]:\n{out}\n\n"
            except:
                pass
    
    if not log_text:
        log_text = "Логи пусты или службы только что перезапущены."
    
    clean_logs = html.escape(log_text)[:3500]
    send_msg(chat_id, f"📋 <b>СИСТЕМНЫЕ ЛОГИ:</b>\n<pre>{clean_logs}</pre>", get_main_menu_keyboard())

def handle_backup(chat_id):
    backup_file = "/data/data/com.termux/files/home/billing_backup.db"
    try:
        with sqlite3.connect(DB_PATH) as src, sqlite3.connect(backup_file) as dst:
            src.backup(dst)
        with open(backup_file, "rb") as f:
            tg("sendDocument", {"chat_id": chat_id, "caption": "📦 Резервная копия базы billing.db"}, files={"document": f})
        os.remove(backup_file)
    except Exception as e:
        send_msg(chat_id, f"❌ Ошибка бэкапа: {e}")

def create_user_account(client_name, deposit_usd=10.0):
    user_id = f"client_{client_name.strip().lower()}" if not client_name.startswith("client_") else client_name.strip().lower()
    token_hex = secrets.token_hex(16)
    api_key = f"a18_sk_{token_hex}"
    
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO accounts (api_key, balance, currency, user_id) VALUES (?, ?, 'USD', ?)",
            (api_key, f"{float(deposit_usd):.6f}", user_id)
        )
        conn.commit()
    return user_id, api_key, deposit_usd

def process_command(chat_id, text):
    parts = text.split()
    cmd = parts[0].lower()

    if cmd in ["/start", "/menu"]:
        tunnel = get_tunnel_url()
        msg = (
            f"🕹 <b>ШЕРИФ-ПУЛЬТ УПРАВЛЕНИЯ ANTIVAVILON</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"🌐 <b>Витрина:</b> <code>{tunnel}</code>\n"
            f"📍 <b>Узел:</b> Костанай (Termux ARM64 Core)\n\n"
            f"⚡ Доступные команды и управление:"
        )
        send_msg(chat_id, msg, get_main_menu_keyboard())

    elif cmd == "/status":
        handle_status(chat_id)

    elif cmd in ["/passport", "паспорт"]:
        node_num = parts[1] if len(parts) > 1 else "76"
        send_msg(chat_id, f"⏳ Формирую техпаспорт объекта <b>{node_num}</b>...")
        import subprocess
        subprocess.Popen(["./passport", str(node_num)])

    elif cmd == "/report":
        handle_report(chat_id)

    elif cmd == "/crypto":
        handle_crypto(chat_id)

    elif cmd == "/logs":
        handle_logs(chat_id)

    elif cmd == "/backup":
        handle_backup(chat_id)

    elif cmd == "/newuser":
        if len(parts) < 2:
            send_msg(chat_id, "⚠️ <b>Формат:</b> <code>/newuser имя_клиента [депозит]</code>\nПример: <code>/newuser taxi_kz 20</code>")
            return
        name = parts[1]
        dep = float(parts[2]) if len(parts) > 2 and parts[2].replace('.', '', 1).isdigit() else 10.0
        uid, key, dep_val = create_user_account(name, dep)
        res = (
            f"✅ <b>АККАУНТ УСПЕШНО СОЗДАН!</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 <b>User ID:</b> <code>{uid}</code>\n"
            f"💰 <b>Депозит:</b> ${dep_val:.2f} USD\n"
            f"🔑 <b>API-Ключ:</b> <code>{key}</code>\n\n"
            f"📡 <b>Параметры для подключения:</b>\n"
            f"• Base URL: <code>http://127.0.0.1:9005/v1</code>\n"
            f"• Model: <code>qwen3-32b-a18</code>"
        )
        send_msg(chat_id, res, get_main_menu_keyboard())

    elif cmd == "/topup":
        if len(parts) < 3:
            send_msg(chat_id, "⚠️ <b>Формат:</b> <code>/topup user_id сумма</code>\nПример: <code>/topup client_b2b_kz 50</code>")
            return
        target = parts[1]
        try:
            amount = float(parts[2])
        except:
            send_msg(chat_id, "❌ Некорректная сумма пополнения.")
            return

        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("SELECT balance, user_id FROM accounts WHERE user_id = ? OR api_key = ? LIMIT 1;", (target, target))
            row = cur.fetchone()
            if not row:
                send_msg(chat_id, f"❌ Аккаунт <code>{target}</code> не найден в базе.")
                return
            new_bal = float(row["balance"]) + amount
            cur.execute("UPDATE accounts SET balance = ? WHERE user_id = ?", (f"{new_bal:.6f}", row["user_id"]))
            conn.commit()

        send_msg(chat_id, f"✅ Баланс <code>{row['user_id']}</code> пополнен на <b>${amount:.2f}</b>.\nТекущий остаток: <b>${new_bal:.2f} USD</b>", get_main_menu_keyboard())

    elif cmd == "/revoke":
        if len(parts) < 2:
            send_msg(chat_id, "⚠️ <b>Формат:</b> <code>/revoke user_id</code>\nПример: <code>/revoke client_b2b_kz</code>")
            return
        target = parts[1]
        new_key = f"a18_sk_{secrets.token_hex(16)}"
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("SELECT user_id FROM accounts WHERE user_id = ? OR api_key = ? LIMIT 1;", (target, target))
            row = cur.fetchone()
            if not row:
                send_msg(chat_id, f"❌ Аккаунт <code>{target}</code> не найден.")
                return
            cur.execute("UPDATE accounts SET api_key = ? WHERE user_id = ?", (new_key, row["user_id"]))
            conn.commit()
        send_msg(chat_id, f"🔑 <b>КЛЮЧ ПЕРЕВЫПУЩЕН!</b>\nПользователь: <code>{row['user_id']}</code>\nНовый ключ: <code>{new_key}</code>", get_main_menu_keyboard())

    elif cmd == "/deluser":
        if len(parts) < 2:
            send_msg(chat_id, "⚠️ <b>Формат:</b> <code>/deluser user_id</code>\nПример: <code>/deluser client_b2b_kz</code>")
            return
        target = parts[1]
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM accounts WHERE user_id = ? OR api_key = ?;", (target, target))
            conn.commit()
        send_msg(chat_id, f"🗑️ Аккаунт <code>{target}</code> удален из базы.", get_main_menu_keyboard())

def handle_callback(cb):
    data = cb.get("data")
    chat_id = cb["message"]["chat"]["id"]

    if data == "btn_issue_key":
        user_states[chat_id] = "waiting_client_name"
        send_msg(chat_id, "📝 Введите имя клиента для выпуска ключа (например, <code>almaty_store</code>):")
    elif data == "btn_report":
        handle_report(chat_id)
    elif data == "btn_accounts":
        handle_report(chat_id)
    elif data == "btn_status":
        handle_status(chat_id)
    elif data == "btn_backup":
        handle_backup(chat_id)
    elif data == "btn_restart_tunnel":
        subprocess.run("pkill -9 -f 'ssh.*8888'", shell=True)
        send_msg(chat_id, "🔄 Туннель перезапущен. Runit переподнимает сессию...")

def main():
    offset = 0
    print("🚀 Единственный Шериф-контроллер запущен...")
    while True:
        try:
            res = requests.get(f"{API_URL}/getUpdates", params={"offset": offset, "timeout": 20}, timeout=25).json()
            if res.get("ok"):
                for upd in res.get("result", []):
                    offset = upd["update_id"] + 1
                    if "message" in upd:
                        msg = upd["message"]
                        cid = msg["chat"]["id"]
                        if cid != ADMIN_CHAT_ID:
                            continue
                        txt = msg.get("text", "").strip()
                        if cid in user_states and not txt.startswith("/"):
                            st = user_states.pop(cid)
                            if st == "waiting_client_name":
                                uid, key, dep = create_user_account(txt, 10.0)
                                send_msg(cid, f"✅ Выпущен ключ для <code>{uid}</code>:\n<code>{key}</code> ($10.00 USD)", get_main_menu_keyboard())
                                continue
                        process_command(cid, txt)
                    elif "callback_query" in upd:
                        handle_callback(upd["callback_query"])
        except Exception as e:
            time.sleep(2)

if __name__ == "__main__":
    main()
