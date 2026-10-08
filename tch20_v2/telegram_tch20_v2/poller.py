#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from pathlib import Path
import sys
import time
import json
import sqlite3
import logging
import urllib.request
import urllib.parse
from datetime import datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ENV_FILE = os.path.join(BASE_DIR, ".env")
LOG_FILE = os.path.join(BASE_DIR, "var", "logs", "telegram_poller.log")
DB_PATH = os.path.join(BASE_DIR, "data", "tch20_ledger.db")
EVIDENCE_FILE = os.path.join(os.path.expanduser("~/AntiVavilon"), "evidence_report.json")

os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("A18_SALES_POLLER")

def load_env_token():
    if not os.path.exists(ENV_FILE):
        logger.error(f"Файл окружения {ENV_FILE} не найден.")
        return None
    with open(ENV_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                val = line.split("=", 1)[1].strip()
                return val.strip("\"'")
    return None

BOT_TOKEN = load_env_token()
if not BOT_TOKEN:
    logger.critical("TELEGRAM_BOT_TOKEN не обнаружен в .env. Аварийный останов.")
    sys.exit(1)

API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

def api_call(method, payload=None, timeout=35):
    url = f"{API_URL}/{method}"
    data = None
    headers = {}
    if payload:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        logger.error(f"Ошибка API Telegram ({method}): {e}")
        return None

def send_msg(chat_id, text):
    return api_call("sendMessage", {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown"
    })

def handle_list():
    if not os.path.exists(DB_PATH):
        return "📁 *Реестр сделок A18*: База не найдена по заданному пути."
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        query = """
            SELECT order_id, client_id, service_code, amount_kzt, stage
            FROM orders
            WHERE order_id NOT LIKE 'ORD-NEG-%'
              AND order_id NOT LIKE 'ORD-INGRESS-%'
              AND order_id NOT LIKE 'TEST-%'
            ORDER BY rowid DESC
            LIMIT 20
        """
        cursor.execute(query)
        rows = cursor.fetchall()

        sum_query = """
            SELECT COUNT(*), COALESCE(SUM(amount_kzt), 0.0)
            FROM orders
            WHERE order_id NOT LIKE 'ORD-NEG-%'
              AND order_id NOT LIKE 'ORD-INGRESS-%'
              AND order_id NOT LIKE 'TEST-%'
        """
        cursor.execute(sum_query)
        total_count, total_sum = cursor.fetchone()
        conn.close()

        if not rows:
            return "📋 *Реестр заказов A18*: Активных боевых проводок нет. Тестовые записи скрыты фильтром."

        res = ["📊 *БОЕВОЙ РЕЕСТР ПРОВОДОК CITADEL A18*\n----------------------------------------"]
        for row in rows:
            order_id, client_id, service_code, amount_kzt, stage = row
            try:
                amt = float(amount_kzt)
                kazna = amt * 0.15
                res.append(f"• `{order_id}` | *{stage}*\n  Сумма: `{amt:,.2f} KZT` (Казна 15%: `{kazna:,.2f} KZT`)\n  Клиент: `{client_id}` | Код: `{service_code}`\n")
            except Exception:
                res.append(f"• `{order_id}` | *{stage}* | `{amount_kzt}` KZT\n")

        kazna_total = total_sum * 0.15
        res.append("----------------------------------------")
        res.append(f"📈 *ФИНАНСОВЫЙ ИТОГ РЕЕСТРА*")
        res.append(f"• Боевых контрактов: `{total_count}`")
        res.append(f"• Общий оборот: `{total_sum:,.2f} KZT`")
        res.append(f"• Фонд Казны A18 (15%): `{kazna_total:,.2f} KZT`")
        return "\n".join(res)
    except Exception as e:
        return f"⚠️ Ошибка чтения реестра: {e}"

def handle_status():
    uptime = time.strftime("%Y-%m-%d %H:%M:%S")
    facts, root_hash = "N/A", "N/A"
    if os.path.exists(EVIDENCE_FILE):
        try:
            with open(EVIDENCE_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
                facts = len(d.get("facts", []))
                root_hash = d.get("integrity", {}).get("latest_hash", "0"*64)[:16]
        except Exception:
            pass
    return (
        "🛡 *СТАТУС УЗЛА CITADEL A18.SYSTEMS*\n"
        "------------------------------------\n"
        f"• Время ядра: `{uptime}`\n"
        f"• Инцидентов в реестре: `{facts}` (ст. Костанай)\n"
        f"• Корень цепи SHA-256: `{root_hash}...`\n"
        "• Модуль: `A18SalesBot Gateway`\n"
        "• Статус: *ONLINE / ACTIVE*"
    )

def handle_acts():
    return (
        "📑 *ЮРИДИЧЕСКИЕ АКТЫ A18*\n"
        "------------------------------------\n"
        "• ACT-EV-010: Зафиксирован (ТЧ-20 ст. Костанай)\n"
        "• Сумма предотвращенного ущерба: 133,676.80 KZT\n"
        "• Фонд Казны A18 (15%): 20,051.52 KZT\n"
        "• Статус: Подписан локальной ЭЦП узла"
    )

def main():
    logger.info("A18SalesBot поллер инициализирован. Запуск loop getUpdates...")
    offset = 0
    backoff = 2

    while True:
        try:
            updates = api_call("getUpdates", {"offset": offset, "timeout": 20}, timeout=30)
            if not updates or not updates.get("ok"):
                time.sleep(backoff)
                backoff = min(backoff * 2, 30)
                continue

            backoff = 2
            for item in updates.get("result", []):
                offset = item["update_id"] + 1
                msg = item.get("message")
                if not msg:
                    continue

                chat_id = msg["chat"]["id"]
                text = (msg.get("text") or "").strip()

                if text == "/start":
                    welcome = (
                        "🏛 *Citadel A18: Коммерческий контур*\n"
                        "------------------------------------\n"
                        "Доступные команды:\n"
                        "/list — Боевой реестр сделок и Казна\n"
                        "/acts — Реестр юридических актов\n"
                        "/status — Состояние и целостность узла\n"
                        "/ping — Проверка связи"
                    )
                    send_msg(chat_id, welcome)
                elif text == "/list":
                    send_msg(chat_id, handle_list())
                elif text == "/acts":
                    send_msg(chat_id, handle_acts())
                elif text == "/status":
                    send_msg(chat_id, handle_status())
                elif text == "/ping":
                    send_msg(chat_id, "🏓 *PONG* | Контур на связи.")
                elif text == "/ack":
                    flag = Path.home() / "AntiVavilon/status/ESCALATION.active"
                    if flag.exists():
                        flag.unlink()
                        send_msg(chat_id, "✅ *Эскалация снята*\nФлаг аварийного режима очищен. Повторы остановлены.")
                        try:
                            from core.event_bus import record_audit
                            record_audit("ESCALATION_ACKED", {"by_chat_id": str(chat_id)})
                        except Exception:
                            pass
                    else:
                        send_msg(chat_id, "ℹ️ Активной эскалации нет. Система в штатном режиме.")
                else:
                    if text.startswith("/"):
                        send_msg(chat_id, "Команда не распознана. Используйте /list, /acts, /status, /ping или /ack.")

        except KeyboardInterrupt:
            logger.info("Поллер остановлен оператором.")
            break
        except Exception as e:
            logger.error(f"Непредвиденный сбой основного цикла: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
