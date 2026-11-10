#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import time
import json
import html
import sqlite3
import subprocess
import socket
import urllib.request
import urllib.parse
from pathlib import Path

BASE = Path("/data/data/com.termux/files/home/AntiVavilon")

def get_tg_credentials():
    token_file = BASE / "data" / "bot_token.txt"
    chat_file = BASE / "data" / "chat_id.txt"
    token = token_file.read_text(encoding="utf-8").strip() if token_file.exists() else ""
    chat_id = chat_file.read_text(encoding="utf-8").strip() if chat_file.exists() else "1853566764"
    return token, chat_id

def check_port(host, port, timeout=0.5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def check_process(name):
    res = subprocess.run(["pgrep", "-f", name], capture_output=True)
    return res.returncode == 0

def collect_metrics():
    db_file = BASE / "orders.db"
    paid_orders = 0
    new_orders = 0
    total_orders = 0
    total_revenue = 0.0
    recent_paid_sum = []

    if db_file.exists():
        try:
            with sqlite3.connect(db_file, timeout=5) as conn:
                cur = conn.cursor()
                
                # 1. Основные заказы
                try:
                    cur.execute("SELECT status, amount FROM orders")
                    rows = cur.fetchall()
                    total_orders += len(rows)
                    for status, amount in rows:
                        st = str(status).upper()
                        amt = float(amount or 0)
                        if st in ("PAID", "SETTLED", "COMPLETED"):
                            paid_orders += 1
                            total_revenue += amt
                            if amt > 0:
                                recent_paid_sum.append(f"{int(amt)} KZT")
                        elif st in ("NEW", "PENDING"):
                            new_orders += 1
                except Exception:
                    pass

                # 2. СТО заказы
                try:
                    cur.execute("SELECT status, amount FROM sto_orders")
                    sto_rows = cur.fetchall()
                    total_orders += len(sto_rows)
                    for status, amount in sto_rows:
                        st = str(status).upper()
                        amt = float(amount or 0)
                        if st in ("PAID", "SETTLED", "ACCEPTED", "COMPLETED"):
                            paid_orders += 1
                            total_revenue += amt
                            if amt > 0:
                                recent_paid_sum.append(f"{int(amt)} KZT")
                        elif st in ("NEW", "PENDING"):
                            new_orders += 1
                except Exception:
                    pass
        except Exception:
            pass

    # Прямая проверка сервисов через сокеты и процессы
    svc_status = {
        "a18-web-8080": "OK" if check_port("127.0.0.1", 8080) else "DOWN",
        "cloudflared": "OK" if check_process("cloudflared") else "DOWN",
        "mesh-watchdog-9999": "OK" if (check_port("127.0.0.1", 9999) or check_process("dashboard.py")) else "DOWN"
    }

    # Сбор памяти
    mem_info = "Недоступно"
    try:
        with open("/proc/meminfo", "r") as f:
            lines = f.readlines()
            mem_total = 0
            mem_avail = 0
            for line in lines:
                if line.startswith("MemTotal:"):
                    mem_total = int(line.split()[1]) // 1024
                elif line.startswith("MemAvailable:"):
                    mem_avail = int(line.split()[1]) // 1024
            mem_used = mem_total - mem_avail
            mem_info = f"Занято: {mem_used}M / Свободно: {mem_avail}M"
    except Exception:
        pass

    # Подсчет отправленных КП
    dispatched_count = 0
    disp_log = BASE / "data" / "crm" / "dispatched_leads.jsonl"
    if disp_log.exists():
        try:
            with open(disp_log, "r", encoding="utf-8") as f:
                dispatched_count = sum(1 for line in f if line.strip())
        except Exception:
            pass
    # Подсчет B2B лидов
    b2b_count = 0
    leads_csv = BASE / "data" / "b2b_leads.csv"
    if leads_csv.exists():
        try:
            with open(leads_csv, "r", encoding="utf-8") as f:
                b2b_count = max(0, sum(1 for line in f if line.strip()) - 1)
        except Exception:
            pass

    return {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total": total_orders,
        "paid": paid_orders,
        "new": new_orders,
        "revenue": f"{int(total_revenue):,} KZT".replace(",", " "),
        "paid_list": ", ".join(recent_paid_sum[-3:]) if recent_paid_sum else "0",
        "services": svc_status,
        "mem": mem_info,
        "b2b_leads": b2b_count,
        "dispatched": dispatched_count
    }

def send_report():
    token, chat_id = get_tg_credentials()
    if not token or not chat_id:
        print("[!] TG Credentials не найдены.")
        return

    m = collect_metrics()
    svc_html = "\n".join([f"  • <code>{html.escape(k)}</code>: <b>{html.escape(v)}</b>" for k, v in m["services"].items()])

    report_text = (
        f"📊 <b>ОПЕРАЦИОННЫЙ ОТЧЕТ СИСТЕМЫ</b>\n"
        f"🕒 <code>{m['timestamp']}</code>\n\n"
        f"💰 <b>Монетизация и Заказы:</b>\n"
        f"  • Касса (Выручка): <b>{m['revenue']}</b>\n"\
        f"  • B2B Лидов в базе: <b>{m.get('b2b_leads', 0)}</b>\n"\
        f"  • КП отправлено в работу: <b>{m.get('dispatched', 0)}</b>\n"\
        f"  • Оплачено (PAID/SETTLED): <b>{m['paid']}</b>\n"
        f"  • Новые (NEW): <b>{m['new']}</b>\n"
        f"  • Всего в базе: <b>{m['total']}</b>\n"
        f"  • Посл. оплаты: <code>{html.escape(m['paid_list'])}</code>\n\n"
        f"⚙️ <b>Статус Сервисов:</b>\n{svc_html}\n\n"
        f"🧠 <b>Память:</b> <code>{html.escape(m['mem'])}</code>\n"
        f"🌐 <b>Вход:</b> https://webapp.a18.systems"
    )

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": report_text,
        "parse_mode": "HTML"
    }).encode("utf-8")

    try:
        req = urllib.request.Request(url, data=payload, method="POST")
        with urllib.request.urlopen(req, timeout=10) as resp:
            print("[✓] Контрольный отчёт доставлен в Telegram!")
    except Exception as e:
        print(f"[!] Сбой отправки: {e}")

if __name__ == "__main__":
    send_report()
