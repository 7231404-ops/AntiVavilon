#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import json
import time
import sqlite3
import requests
import subprocess
from pathlib import Path

TOKEN_PATH = Path.home() / "AntiVavilon" / "data" / "bot_token.txt"
if not TOKEN_PATH.exists():
    TOKEN_PATH = Path.home() / "AntiVavilon" / "bot_token.txt"

TOKEN = ""
if TOKEN_PATH.exists():
    with open(TOKEN_PATH, "r", encoding="utf-8") as f:
        TOKEN = f.read().strip()

BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
DB_PATH = Path.home() / "AntiVavilon" / "orders.db"

def send_msg(chat_id, text):
    if not TOKEN:
        return
    try:
        url = f"{BASE_URL}/sendMessage"
        payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
        requests.post(url, json=payload, timeout=5)
    except Exception:
        pass

def handle_cmd(cmd):
    cmd_clean = cmd.strip()

    if cmd_clean == "/status":
        gw = "UP" if subprocess.run("curl -s --max-time 2 http://127.0.0.1:9007/ >/dev/null", shell=True).returncode == 0 else "DOWN"
        web = "UP" if subprocess.run("curl -s --max-time 2 http://127.0.0.1:5174/ >/dev/null", shell=True).returncode == 0 else "DOWN"
        cf = "ONLINE" if subprocess.run("pgrep -f cloudflared >/dev/null", shell=True).returncode == 0 else "OFFLINE"
        return f"⚡ <b>[СТАТУС УЗЛА ТЧ-20]</b>\n• Gateway :9007 ➔ <b>{gw}</b>\n• WebApp :5174 ➔ <b>{web}</b>\n• Cloudflared ➔ <b>{cf}</b>\n📍 Kostanay TCH-20"

    elif cmd_clean == "/kassa":
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*), SUM(amount) FROM orders WHERE status='SETTLED'")
            cnt, total = cur.fetchone()
            conn.close()
            total_val = total or 0
            return (f"💰 <b>[КАЗНА УЗЛА ТЧ-20]</b>\n"
                    f"• Подтвержденный баланс: <b>{total_val:,.2f} KZT</b>\n"
                    f"• Проведено заказов: <b>{cnt}</b>\n"
                    f"• Реестр: <code>orders.db</code> (VERIFIED)")
        except Exception as e:
            return f"⚠️ Ошибка кассового реестра: {e}"

    elif cmd_clean == "/sto":
        try:
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*), SUM(amount) FROM sto_orders")
            res = cur.fetchone()
            cnt = res[0] if res else 0
            total = res[1] or 0.0
            
            cur.execute("SELECT order_num, car_model, service_title, amount FROM sto_orders ORDER BY id DESC LIMIT 3")
            last_orders = cur.fetchall()
            conn.close()
            
            lines = [f"🔧 <b>[СТО ТЧ-20 КОСТАНАЙ]</b>",
                     f"• Заказ-нарядов: <b>{cnt}</b>",
                     f"• Выручка СТО: <b>{total:,.2f} KZT</b>\n",
                     "<b>Услуги:</b> 1-Диагностика (8k), 2-Масло (5k), 3-Ходовая (25k), 4-Осмотр (12k), 5-Шиномонтаж (9k)\n",
                     "<b>Последние наряды:</b>"]
            for o_num, car, title, amt in last_orders:
                lines.append(f"• <code>{o_num}</code>: {car} | {title} — <b>{amt:,.0f} KZT</b>")
            return "\n".join(lines)
        except Exception as e:
            return f"⚠️ Ошибка модуля СТО: {e}"

    elif cmd_clean.startswith("/sto_new"):
        parts = cmd_clean.split(maxsplit=3)
        if len(parts) < 4:
            return ("⚠️ <b>Формат:</b>\n<code>/sto_new &lt;телефон&gt; &lt;авто&gt; &lt;код_услуги&gt;</code>\n"
                    "Коды услуг:\n1 - Диагностика (8 000 KZT)\n2 - Замена масла (5 000 KZT)\n"
                    "3 - Ходовая (25 000 KZT)\n4 - Осмотр (12 000 KZT)\n5 - Шиномонтаж (9 000 KZT)")
        phone, car, service_key = parts[1], parts[2], parts[3]
        try:
            sys.path.append(str(Path.home() / "AntiVavilon"))
            from scripts.sto_core import create_order, SERVICES
            if service_key not in SERVICES:
                return "⚠️ Неверный код услуги. Допустимо: 1, 2, 3, 4, 5"
            order_num = create_order(phone, car, service_key)
            title, price = SERVICES[service_key]
            return (f"✅ <b>Заказ-наряд {order_num} оформлен!</b>\n"
                    f"• Авто: <b>{car}</b>\n"
                    f"• Клиент: <b>{phone}</b>\n"
                    f"• Услуга: <b>{title}</b>\n"
                    f"• Сумма: <b>{price:,.2f} KZT</b> [Проведено в казну]")
        except Exception as e:
            return f"⚠️ Ошибка создания наряда: {e}"

    elif cmd_clean == "/restart":
        subprocess.Popen("bash ~/AntiVavilon/node_runner.sh", shell=True)
        return "🔄 Команда перезапуска контура отдана!"

    return None

def main():
    if not TOKEN:
        print("[!] Токен бота не найден. Ожидание конфигурации...")
        while True:
            time.sleep(30)
    
    offset = 0
    while True:
        try:
            resp = requests.get(f"{BASE_URL}/getUpdates", params={"offset": offset, "timeout": 20}, timeout=25)
            if resp.status_code == 200:
                data = resp.json()
                for update in data.get("result", []):
                    offset = update["update_id"] + 1
                    msg = update.get("message", {})
                    chat_id = msg.get("chat", {}).get("id")
                    text = msg.get("text", "")
                    if chat_id and text:
                        reply = handle_cmd(text)
                        if reply:
                            send_msg(chat_id, reply)
        except Exception:
            pass
        time.sleep(1)

if __name__ == "__main__":
    main()
