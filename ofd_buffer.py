import sqlite3
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
import json

conn = sqlite3.connect('/data/data/com.termux/files/home/AntiVavilon/ofd_queue.db', check_same_thread=False)
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS receipts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        payload TEXT,
        status TEXT,
        created_at INTEGER
    )
''')
conn.commit()

class OFDBufferHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get('content-length', 0))
        data = self.rfile.read(length).decode('utf-8')
        cursor.execute(
            "INSERT INTO receipts (payload, status, created_at) VALUES (?, 'QUEUED', ?)",
            (data, int(time.time()))
        )
        conn.commit()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(b'{"status":"BUFFERED_LOCAL","code":0}')

    def do_GET(self):
        cursor.execute("SELECT count(*) FROM receipts WHERE status='QUEUED'")
        count = cursor.fetchone()[0]
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({"queued_receipts": count}).encode())

    def log_message(self, format, *args):
        return

if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1', 8091), OFDBufferHandler)
    print("[A18] Буфер ОФД слушает порт 8091...")
    server.serve_forever()
