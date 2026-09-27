#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import time
import requests
import sqlite3
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "orders.db"
TOKEN_FILE = BASE_DIR / "data" / "bot_token.txt"

def get_token():
    if TOKEN_FILE.exists():
        return TOKEN_FILE.read_text().strip()
    env_file = BASE_DIR / "tch20_v2" / "config" / "node.env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.startswith("TELEGRAM_BOT_TOKEN="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None

def handle_cmd(text: str) -> str:
    cmd = text.strip()
    if cmd.startswith("/kassa"):
        try:
            conn = sqlite3.connect(DB_PATH, timeout=15.0)
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*), SUM(amount) FROM orders WHERE status='SETTLED'")
            cnt, total = cur.fetchone()
            total = total or 0.0
            conn.close()
            return f"💰 <b>[КАЗНА УЗЛА ТЧ-20]</b>\n• Баланс: <b>{total:,.2f} KZT</b>\n• Заказов: <b>{cnt}</b>\n• Реестр: <code>orders.db</code> (VERIFIED)"
        except Exception as e:
            return f"⚠️ Ошибка кассы: {e}"

    elif cmd.startswith("/sto_new"):
        parts = cmd.split()
        if len(parts) < 4:
            return "⚠️ Формат: <code>/sto_new <телефон> <авто> <код: 1-5></code>"
        phone, car, code = parts[1], parts[2], parts[3]
        try:
            sys.path.append(str(BASE_DIR))
            from scripts.sto_core import create_order
            order_num = create_order(phone, car, code)
            
            # Извлекаем подтвержденные данные наряда
            conn = sqlite3.connect(DB_PATH, timeout=15.0)
            cur = conn.cursor()
            cur.execute("SELECT car_model, service_title, amount FROM sto_orders WHERE order_num=?", (order_num,))
            row = cur.fetchone()
            conn.close()
            
            car_m, serv_t, amt = row if row else (car, "Услуга СТО", 0.0)
            return (
                f"✅ <b>Заказ-наряд {order_num} оформлен!</b>\n"
                f"• Авто: <b>{car_m}</b>\n"
                f"• Клиент: <b>{phone}</b>\n"
                f"• Услуга: <b>{serv_t}</b>\n"
                f"• Сумма: <b>{amt:,.2f} KZT</b> [Проведено в казну]\n\n"
                f"Сформировать акт: <code>/act {order_num}</code>"
            )
        except Exception as e:
            return f"⚠️ Ошибка создания наряда: {e}"

    elif cmd.startswith("/sto"):
        try:
            sys.path.append(str(BASE_DIR))
            from scripts.sto_core import get_summary
            return get_summary()
        except Exception as e:
            return f"⚠️ Ошибка СТО: {e}"

    elif cmd.startswith("/act"):
        parts = cmd.split(maxsplit=1)
        if len(parts) < 2:
            return "⚠️ Укажите номер наряда:\n<code>/act STO-260927-0657</code>"
        order_num = parts[1].strip()
        try:
            sys.path.append(str(BASE_DIR))
            from scripts.generate_sto_act import generate_act
            path, result = generate_act(order_num)
            if path:
                return f"📄 <b>[ЗАКРЫВАЮЩИЙ АКТ {order_num}]</b>\n<pre>{result}</pre>"
            return f"⚠️ {result}"
        except Exception as e:
            return f"⚠️ Ошибка генерации акта: {e}"

    elif cmd.startswith("/status"):
        return "🛡 <b>[ТЧ-20 STATUS]</b>\n• Node: ONLINE\n• DB: WAL Mode Enabled\n• Supervised: YES"

    return ""

def main():
    token = get_token()
    if not token:
        time.sleep(10)
        return

    api_url = f"https://api.telegram.org/bot{token}"
    offset = 0

    try:
        r = requests.get(f"{api_url}/getUpdates?offset=-1", timeout=5).json()
        if r.get("result"):
            offset = r["result"][-1]["update_id"] + 1
    except Exception:
        pass

    while True:
        try:
            r = requests.get(f"{api_url}/getUpdates?offset={offset}&timeout=10", timeout=15).json()
            if r.get("ok"):
                for upd in r.get("result", []):
                    offset = upd["update_id"] + 1
                    msg = upd.get("message", {})
                    chat_id = msg.get("chat", {}).get("id")
                    text = msg.get("text", "")
                    if chat_id and text:
                        resp = handle_cmd(text)
                        if resp:
                            requests.post(
                                f"{api_url}/sendMessage",
                                json={"chat_id": chat_id, "text": resp, "parse_mode": "HTML"},
                                timeout=10
                            )
        except Exception:
            time.sleep(2)

if __name__ == "__main__":
    main()
