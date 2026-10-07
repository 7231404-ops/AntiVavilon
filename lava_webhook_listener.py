#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import sqlite3
import requests
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from datetime import datetime

ROOT_DIR = Path(__file__).resolve().parent
DB_FILE = ROOT_DIR / "data/antivavilon.db"
BOT_TOKEN = "REDACTED_TG_TOKEN"
CHAT_ID = "1853566764"

# Инициализация таблицы оплат
conn = sqlite3.connect(DB_FILE)
cur = conn.cursor()
cur.execute("""
    CREATE TABLE IF NOT EXISTS lava_orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id TEXT UNIQUE,
        amount REAL,
        currency TEXT,
        buyer_email TEXT,
        created_at TEXT
    )
""")
conn.commit()
conn.close()

def notify_telegram(amount, currency, email, order_id):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    text = (
        "💰 **УСПЕШНАЯ ОПЛАТА НА LAVA.TOP!**\n\n"
        f"• **Сумма:** {amount} {currency}\n"
        f"• **Покупатель:** `{email}`\n"
        f"• **Заказ ID:** `{order_id}`\n"
        f"• **Время:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        "⚡ Заказ зафиксирован в AntiVavilon OS."
    )
    try:
        requests.post(url, data={"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}, timeout=10)
    except Exception as e:
        print(f"Ошибка отправки TG: {e}")

class LavaWebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_length)
        
        try:
            payload = json.loads(post_data.decode("utf-8"))
            print(f"📥 Получен вебхук: {payload}")
            
            # Обработка структуры вебхука Lava.top
            order_id = str(payload.get("order_id", payload.get("id", "UNKNOWN")))
            amount = float(payload.get("amount", payload.get("price", 0.0)))
            currency = str(payload.get("currency", "RUB"))
            email = str(payload.get("email", payload.get("buyer_email", "anonymous")))

            # Запись в локальную базу данных
            conn = sqlite3.connect(DB_FILE)
            cur = conn.cursor()
            cur.execute("""
                INSERT OR IGNORE INTO lava_orders (order_id, amount, currency, buyer_email, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (order_id, amount, currency, email, datetime.now().isoformat()))
            conn.commit()
            conn.close()

            # Уведомление в Telegram
            notify_telegram(amount, currency, email, order_id)

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"status":"ok"}')

        except Exception as e:
            print(f"❌ Ошибка парсинга вебхука: {e}")
            self.send_response(400)
            self.end_headers()

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"AntiVavilon Lava Webhook Listener is ACTIVE.")

def run_server(port=8880):
    server_address = ("", port)
    httpd = HTTPServer(server_address, LavaWebhookHandler)
    print(f"🚀 Вебхук-сервер запущен на порту {port}...")
    httpd.serve_forever()

if __name__ == "__main__":
    run_server()
