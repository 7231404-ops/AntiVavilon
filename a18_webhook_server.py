#!/usr/bin/env python3
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import urllib.parse
import subprocess
import sys
import os

PORT = 8080

class WebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        try:
            data = json.loads(post_data)
            name = data.get("name", "Клиент с витрины")
            username = data.get("username", "")
            user_id = data.get("user_id", 0)
            param = data.get("param", "general")

            # Вызов ядра перехвата лидов
            cmd = ["python3", os.path.expanduser("~/AntiVavilon/a18_lead_hook.py"), param]
            subprocess.Popen(cmd)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "success", "message": "Lead captured"}).encode())
        except Exception as e:
            self.send_response(400)
            self.end_headers()

    def do_GET(self):
        # Поддержка простых GET Webhook (deep links)
        parsed_path = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed_path.query)
        
        param = params.get('param', ['general'])[0]
        cmd = ["python3", os.path.expanduser("~/AntiVavilon/a18_lead_hook.py"), param]
        subprocess.Popen(cmd)

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps({"status": "success", "message": "GET Lead captured"}).encode())

    def log_message(self, format, *args):
        return # Отключение спам-логов в консоль

if __name__ == "__main__":
    server = HTTPServer(('0.0.0.0', PORT), WebhookHandler)
    print(f"🚀 A18 Webhook Receiver запущен на порту {PORT}...")
    server.serve_forever()
