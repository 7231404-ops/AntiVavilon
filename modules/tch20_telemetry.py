#!/usr/bin/env python3
import http.server
import socketserver
import json

PORT = 8088

class TelemetryHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        data = {
            "node": "ТЧ-20 ст. Костанай",
            "status": "AIR-GAP ACTIVE",
            "frequency_hz": 432,
            "trl": 6,
            "documents_fts5": 10796,
            "response": "200 OK"
        }
        self.wfile.write(json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8'))

    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    with socketserver.TCPServer(("127.0.0.1", PORT), TelemetryHandler) as httpd:
        httpd.serve_forever()
