import os, json, re, sqlite3, random, datetime, requests
from http.server import HTTPServer, BaseHTTPRequestHandler

TOKEN_PATH = os.path.expanduser('~/AntiVavilon/config/bot_token.txt')
DB_PATH = os.path.expanduser('~/AntiVavilon/data/mustang_depot.db')
ADMIN_CHAT_ID = "1853566764"

class KaspiHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        try:
            data = json.loads(post_data)
            text = data.get("text", "")
            title = data.get("title", "")
            full_msg = f"{title} {text}"

            # Парсинг суммы: ищем паттерн вроде "20 000 ₸", "20000 KZT", "20000 T"
            amount_match = re.search(r'([\d\s]+)\s*(?:₸|тг|тенге|KZT)', full_msg, re.IGNORECASE)
            amount = amount_match.group(1).replace(" ", "") if amount_match else "0"

            # Парсинг отправителя / комментария
            sender_match = re.search(r'от\s+([A-Za-zА-Яа-яЁё\s]+)', full_msg, re.IGNORECASE)
            sender = sender_match.group(1).strip() if sender_match else "Kaspi Клиент"

            # Генерация токена доступа
            vip_code = f"VIP_{random.randint(10000000, 99999999)}"
            link = f"https://t.me/A18_SYSTEMS_bot?start={vip_code}"
            exp = (datetime.date.today() + datetime.timedelta(days=30)).strftime('%Y-%m-%d')

            # Запись в SQLite
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO subs (phone, amount, link, exp, code, telegram_id) VALUES (?, ?, ?, ?, ?, NULL)",
                (sender, amount, link, exp, vip_code)
            )
            conn.commit()
            conn.close()

            # Отправка уведомления администратору в Telegram
            if os.path.exists(TOKEN_PATH):
                bot_token = open(TOKEN_PATH).read().strip()
                msg = (
                    f"⚡ *АВТО-КАССА KASPI: НОВАЯ ОПЛАТА!*\n\n"
                    f"👤 Отправитель: `{sender}`\n"
                    f"💰 Сумма: `{amount} ₸`\n"
                    f"🔑 Токен: `{vip_code}`\n"
                    f"📅 Срок до: `{exp}`\n\n"
                    f"🔗 *Ссылка для выдачи:*\n{link}"
                )
                requests.post(
                    f"https://api.telegram.org/bot{bot_token}/sendMessage",
                    data={"chat_id": ADMIN_CHAT_ID, "text": msg, "parse_mode": "Markdown"},
                    timeout=5
                )

            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(b'{"status": "ok"}')

        except Exception as e:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(str(e).encode('utf-8'))

    def log_message(self, format, *args):
        return

if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1', 8765), KaspiHandler)
    print("💳 Kaspi Webhook Gateway слушает порт 8765...")
    server.serve_forever()
