import http.server
import socketserver
import json
import urllib.request
import os

PORT = 8080
TOKEN = "    from telegram_core import BOT_TOKEN, ADMIN_CHAT_ID"
CHAT_ID = ""

class A18Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/app':
            self.path = '/index.html'
        return super().do_GET()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        # 1. Логируем в файл
        leads_path = os.path.expanduser('~/AntiVavilon/data/leads.log')
        with open(leads_path, 'a', encoding='utf-8') as f:
            f.write(post_data + '\n')
            
        # 2. Отправляем в Telegram
        try:
            data = json.loads(post_data)
            msg = f"🚀 *НОВАЯ ЗАЯВКА A18.SYSTEMS*\n\n👤 *Имя:* {data.get('name', '—')}\n📞 *Телефон:* {data.get('phone', '—')}\n🏢 *Компания:* {data.get('company', '—')}\n💬 *Задача:* {data.get('task', '—')}"
            
            if TOKEN and CHAT_ID:
                url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
                payload = json.dumps({"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"}).encode('utf-8')
                req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
                urllib.request.urlopen(req, timeout=3)
        except Exception:
            pass

        # 3. Успешный ответ клиенту
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(b'{"status":"success","message":"Lead received"}')

if __name__ == "__main__":
    web_dir = os.path.expanduser('~/AntiVavilon')
    if os.path.exists(web_dir):
        os.chdir(web_dir)
    with socketserver.TCPServer(("", PORT), A18Handler) as httpd:
        httpd.serve_forever()
