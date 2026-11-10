import http.server
import socketserver
import urllib.parse
import sqlite3
import time
import urllib.request
import os
import threading

PORT = int(os.getenv('GUMROAD_PORT', '8085'))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

_env_path = os.path.join(BASE_DIR, 'config', 'gumroad.env')
if os.path.exists(_env_path):
    with open(_env_path, encoding='utf-8') as _f:
        for _line in _f:
            _line = _line.strip()
            if _line and not _line.startswith('#') and '=' in _line:
                _k, _v = _line.split('=', 1)
                os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))

TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', '')
TELEGRAM_CHAT_ID = os.getenv('CHAT_ID', '')

_db_env = os.getenv('GUMROAD_DB', '').strip()
DB_PATH = _db_env if _db_env else os.path.join(BASE_DIR, 'gumroad_orders.db')


def log(msg):
    ts = time.strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{ts}] {msg}", flush=True)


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
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        log("telegram: skip, no token/chat_id")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'Markdown'
    }).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=5)
        log("telegram: sent ok")
    except Exception as e:
        log(f"telegram: ERROR {e}")


def parse_payload(form_data):
    sale_id = form_data.get('sale_id', [''])[0].strip()
    if not sale_id:
        return None, "missing sale_id"

    price_raw = form_data.get('price', [''])[0].strip()
    if price_raw == '':
        return None, "missing price"
    try:
        price = int(price_raw)
    except ValueError:
        return None, f"invalid price: {price_raw!r}"
    if price < 0:
        return None, f"negative price: {price}"

    product_name = form_data.get('product_name', ['Unknown'])[0].strip(" '\"")
    test_raw = form_data.get('test', [''])[0].strip().lower()
    is_test = 1 if test_raw in ('true', '1', 'yes') else 0

    return {
        'sale_id': sale_id,
        'resource_name': form_data.get('resource_name', ['sale'])[0],
        'product_name': product_name,
        'email': form_data.get('email', [''])[0],
        'price': price,
        'currency': form_data.get('currency', ['usd'])[0],
        'variant': form_data.get('variants[Tier]', form_data.get('variant', ['Standard']))[0],
        'is_test': is_test,
    }, None


class Handler(http.server.BaseHTTPRequestHandler):
    def _reply(self, code, body):
        self.send_response(code)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            length = int(self.headers.get('Content-Length', 0))
        except ValueError:
            self._reply(400, b"bad content-length")
            return
        raw = self.rfile.read(length).decode('utf-8', errors='replace')
        form_data = urllib.parse.parse_qs(raw, keep_blank_values=True)

        fields, err = parse_payload(form_data)
        if err:
            log(f"reject: {err}")
            self._reply(400, err.encode())
            return

        try:
            conn = sqlite3.connect(DB_PATH, timeout=5)
            c = conn.cursor()
            c.execute("""INSERT INTO events
                         (sale_id, resource_name, product_name, buyer_email, price, currency, variant, is_test, timestamp)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                         ON CONFLICT(sale_id, resource_name) DO NOTHING""",
                      (fields['sale_id'], fields['resource_name'], fields['product_name'],
                       fields['email'], fields['price'], fields['currency'], fields['variant'],
                       fields['is_test'], time.time()))
            inserted = c.rowcount > 0
            conn.commit()
            conn.close()
        except Exception as e:
            log(f"db ERROR: {e}")
            self._reply(500, b"db error")
            return

        if not inserted:
            log(f"dup: sale_id={fields['sale_id']} skipped")
            self._reply(200, b"OK")
            return

        msg = (
            f"🛍 **НОВАЯ ПРОДАЖА!**\n\n"
            f"📦 **Товар:** {fields['product_name']}\n"
            f"💰 **Сумма:** {fields['price'] / 100:.2f} {fields['currency'].upper()}\n"
            f"👤 **Покупатель:** {fields['email']}\n"
            f"🧪 **Тестовый:** {'Да' if fields['is_test'] else 'Нет'}\n"
            f"🆔 **ID:** `{fields['sale_id']}`\n\n"
            f"🚀 _AntiVavilon System_"
        )
        threading.Thread(target=send_telegram, args=(msg,), daemon=True).start()
        log(f"ok: sale_id={fields['sale_id']} test={fields['is_test']} price={fields['price']}")
        self._reply(200, b"OK")

    def do_GET(self):
        self._reply(200, b"Gumroad Ping Node v2: Active")

    def log_message(self, fmt, *args):
        pass


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == '__main__':
    init_db()
    log(f"v2 start: DB={DB_PATH} PORT={PORT} token={'set' if TELEGRAM_TOKEN else 'MISSING'} chat={'set' if TELEGRAM_CHAT_ID else 'MISSING'}")
    with ThreadingHTTPServer(('127.0.0.1', PORT), Handler) as server:
        server.serve_forever()
