#!/usr/bin/env python3
import os
import json
from http.server import SimpleHTTPRequestHandler, HTTPServer
from datetime import datetime

PORT = 8888
PUBLIC_DIR = os.path.expanduser("~/AntiVavilon/public")
LOG_FILE = os.path.expanduser("~/AntiVavilon/logs/telemetry.jsonl")

os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

class GatewayHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def do_POST(self):
        if self.path == "/api/telemetry":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                data = json.loads(body.decode("utf-8"))
            except Exception:
                data = {"raw": body.decode("utf-8", errors="ignore")}
            
            data["server_ts"] = datetime.utcnow().isoformat() + "Z"
            data["client_ip"] = self.client_address[0]
            
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(data, ensure_ascii=False) + "\n")
            
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(b'{"status":"ok","received":true}')
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format, *args):
        return

if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", PORT), GatewayHandler)
    server.serve_forever()
