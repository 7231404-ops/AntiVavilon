import http.server
import socketserver
import urllib.parse
import sqlite3
import time
import urllib.request
import os
import threading

PORT = 8085
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'gumroad_orders.db')

# --- НАСТРОЙКИ ОКРУЖЕНИЯ И TELEGRAM ---
def _load_env():
    env_file = os.path.join(BASE_DIR, '.env')
    if os.path.exists(env_file):
        with open(env_file, 'r', encoding='utf-8') as f:
            for l in f:
                l = l.strip()
                if l and not l.startswith('#') and '=' in l:
                    k, v = l.split('=', 1)
                    k, v = k.strip(), v.strip().strip('"\'')
                    if k not in os.environ:
                        os.environ[k] = v

_load_env()

TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', 'DEFAULT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('CHAT_ID', os.getenv('TELEGRAM_CHAT_ID', 'DEFAULT_CHAT_ID'))

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS events
                 (sale_id TEXT PRIMARY KEY, resource_name TEXT, product_name TEXT,
                  buyer_email TEXT, price INTEGER, currency TEXT, variant TEXT,
                  is_test INTEGER, timestamp REAL)""")
    conn.commit()
    conn.close()

def send_telegram(message):
    if not TELEGRAM_TOKEN or 'DEFAULT_' in TELEGRAM_TOKEN or 'ВАШ_' in TELEGRAM_TOKEN:
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'Markdown'
    }).encode()
    req = urllib.request.Request(url, data=data)
    try:
        urllib.request.urlopen(req, timeout=5)
    except Exception as e:
        print("[-] Ошибка отправки в Telegram:", e)

class GumroadHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8', 'ignore')
        form_data = urllib.parse.parse_qs(post_data)

        sale_id = form_data.get('sale_id', [f"order_{int(time.time())}"])[0]
        resource_name = form_data.get('resource_name', ['sale'])[0]
        product_name = form_data.get('product_name', ['Unknown'])[0].strip(" '\"")
        email = form_data.get('email', [''])[0]
        price = int(form_data.get('price', [0])[0])
        currency = form_data.get('currency', ['usd'])[0]
        variant = form_data.get('variants[Tier]', form_data.get('variant', ['Standard']))[0]
        is_test = 1 if form_data.get('test', ['false'])[0].lower() == 'true' else 0

        is_new = False
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT sale_id FROM events WHERE sale_id = ?", (sale_id,))
            if not c.fetchone():
                is_new = True
                c.execute("""INSERT INTO events
                             (sale_id, resource_name, product_name, buyer_email, price, currency, variant, is_test, timestamp)
                             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                          (sale_id, resource_name, product_name, email, price, currency, variant, is_test, time.time()))
                conn.commit()
            conn.close()
        except Exception as e:
            print("[-] Ошибка SQLite:", e)

        if is_new:
            message = (
                f"🛍 **НОВАЯ ПРОДАЖА!**\n\n"
                f"📦 **Товар:** {product_name}\n"
                f"💰 **Сумма:** {price / 100:.2f} {currency.upper()}\n"
                f"👤 **Покупатель:** {email}\n"
                f"🧪 **Тестовый:** {'Да' if is_test else 'Нет'}\n"
                f"🆔 **ID:** `{sale_id}`\n\n"
                f"🚀 _AntiVavilon Production Mesh_"
            )
            threading.Thread(target=send_telegram, args=(message,)).start()

        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(b"OK")

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        self.wfile.write(b"Gumroad Ping Node: Active")

    def log_message(self, format, *args):
        pass

class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

if __name__ == '__main__':
    init_db()
    with ThreadingHTTPServer(('127.0.0.1', PORT), GumroadHandler) as server:
        print(f"[*] Gumroad Ping узел слушает http://127.0.0.1:{PORT}")
        server.serve_forever()
