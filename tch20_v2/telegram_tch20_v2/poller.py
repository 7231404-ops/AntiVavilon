#!/data/data/com.termux/files/usr/bin/python3
import os
import sys
import time
import subprocess
import sqlite3
import requests
from pathlib import Path

BASE_DIR = Path("/data/data/com.termux/files/home/AntiVavilon/tch20_v2")
DB_PATH = BASE_DIR / "data" / "tch20_ledger.db"

BOT_TOKEN = "***REMOVED_A18_OLD_3***"

def send_msg(chat_id, text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    try:
        r = requests.post(url, data=payload, timeout=5)
        print(f"[SEND] Status: {r.status_code}, Res: {r.text}")
    except Exception as e:
        print(f"[ERR] Send failed: {e}")

def get_status():
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        integrity = cur.execute("PRAGMA integrity_check;").fetchone()[0]
        paid_cnt = cur.execute("SELECT count(*) FROM orders WHERE stage = 'PAID';").fetchone()[0]
        sum_kzt = cur.execute("SELECT coalesce(sum(amount_kzt), 0) FROM orders WHERE stage = 'PAID';").fetchone()[0]
        acts_cnt = cur.execute("SELECT count(*) FROM closing_acts;").fetchone()[0]
        conn.close()
    except Exception as e:
        return f"⚠️ Ошибка базы данных: {e}"

    bat = subprocess.getoutput("termux-battery-status 2>/dev/null | grep -E '\"percentage\"|\"status\"' | tr -d '\", '")
    cron_pid = subprocess.getoutput("pgrep crond | head -n1")
    cron_st = f"ONLINE (PID {cron_pid})" if cron_pid else "OFFLINE"

    return (
        f"📊 <b>ТЕЛЕМЕТРИЯ УЗЛА ТЧ-20</b>\n\n"
        f"⚙️ <b>Инфраструктура:</b>\n"
        f"• Планировщик crond: <code>{cron_st}</code>\n"
        f"• Питание: <code>{bat}</code>\n\n"
        f"🛡 <b>Zero-Trust:</b>\n"
        f"• Integrity: <code>{integrity}</code>\n\n"
        f"💰 <b>Клиринг:</b>\n"
        f"• Заказов PAID: <code>{paid_cnt}</code>\n"
        f"• Оборот: <code>{sum_kzt} KZT</code>\n"
        f"• Актов: <code>{acts_cnt}</code>"
    )

def get_acts():
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        rows = cur.execute("SELECT act_number, order_id, created_at, act_hash FROM closing_acts ORDER BY rowid DESC LIMIT 5;").fetchall()
        conn.close()
        if not rows:
            return "📄 Выпущенных актов пока нет."
        
        msg = "📄 <b>ПОСЛЕДНИЕ АКТЫ (Zero-Trust Sidecar):</b>\n\n"
        for r in rows:
            msg += f"• <b>{r[0]}</b>\n  Заказ: <code>{r[1]}</code>\n  Хэш: <code>{r[3][:16]}...</code>\n  Дата: {r[2]}\n\n"
        return msg
    except Exception as e:
        return f"⚠️ Ошибка получения актов: {e}"

def main():
    print("[INIT] Запуск унифицированного поллера ТЧ-20...")
    offset = 0
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    
    while True:
        try:
            res = requests.get(url, params={"offset": offset, "timeout": 10}, timeout=12)
            if res.status_code == 200:
                data = res.json()
                for update in data.get("result", []):
                    offset = update["update_id"] + 1
                    msg = update.get("message") or update.get("edited_message") or {}
                    chat_id = msg.get("chat", {}).get("id")
                    text = (msg.get("text") or "").strip().lower()

                    if not chat_id:
                        continue

                    print(f"[RECV] Chat: {chat_id}, Text: '{text}'")

                    if "status" in text:
                        send_msg(chat_id, get_status())
                    elif "acts" in text:
                        send_msg(chat_id, get_acts())
                    elif "ping" in text:
                        send_msg(chat_id, "🏓 <b>PONG:</b> Контур ТЧ-20 на связи и работает автономно.")
                    elif "start" in text or "help" in text:
                        reply = (
                            "🎛 <b>ПУЛЬТ УПРАВЛЕНИЯ ТЧ-20</b>\n\n"
                            "/status — Моментальный срез телеметрии\n"
                            "/acts — Реестр закрытых актов\n"
                            "/ping — Проверка отклика узла"
                        )
                        send_msg(chat_id, reply)
        except Exception as e:
            print(f"[ERR] Loop error: {e}")
            time.sleep(2)

if __name__ == "__main__":
    main()
