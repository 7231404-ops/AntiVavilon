#!/usr/bin/env python3
import os, json, sqlite3, subprocess
from http.server import HTTPServer, SimpleHTTPRequestHandler
import urllib.parse

BASE_DIR = os.path.expanduser("~/AntiVavilon")
DB_PATH = os.path.join(BASE_DIR, "data/knowledge_base.db")
SCRIPT_RENDER = os.path.join(BASE_DIR, "scripts/generate_composite.sh")
SCRIPT_VERIFY = os.path.join(BASE_DIR, "scripts/verify_chain.py")
OUTPUT_VIDEO = os.path.join(BASE_DIR, "output/tch20_crt_production.mp4")

class TCH20Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        
        # 1. Список инцидентов
        if url.path == "/api/incidents":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            data = []
            if os.path.exists(DB_PATH):
                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                cur.execute("SELECT id, incident_date, event_category, rolling_stock, root_cause FROM ktz_incidents ORDER BY id DESC LIMIT 10;")
                for r in cur.fetchall():
                    data.append({
                        "id": r[0], "date": r[1], "category": r[2],
                        "stock": r[3], "cause": r[4]
                    })
                conn.close()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))
        
        # 2. Статус верификации хэш-цепи
        elif url.path == "/api/verify_ledger":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            
            status = "UNKNOWN"
            details = "Скрипт верификации не найден"
            if os.path.exists(SCRIPT_VERIFY):
                res = subprocess.run(["python3", SCRIPT_VERIFY], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                out = res.stdout.strip()
                if "✅" in out or "подтверждена" in out:
                    status = "VALID"
                    details = out
                else:
                    status = "TAMPERED"
                    details = out or res.stderr.strip()
            self.wfile.write(json.dumps({"status": status, "details": details}, ensure_ascii=False).encode("utf-8"))

        # 3. Генерация видео
        elif url.path == "/api/render":
            qs = urllib.parse.parse_qs(url.query)
            inc_id = qs.get("id", [None])[0]
            status = "ERROR"
            msg = "Неверный ID"

            if inc_id and os.path.exists(DB_PATH):
                conn = sqlite3.connect(DB_PATH)
                cur = conn.cursor()
                cur.execute("SELECT event_category, rolling_stock, root_cause FROM ktz_incidents WHERE id = ?;", (inc_id,))
                row = cur.fetchone()
                conn.close()

                if row:
                    title = f"{row[0]} ({row[1]})"
                    cause = f"Причина: {row[2][:60]}..."
                    res = subprocess.run([SCRIPT_RENDER, title, cause], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                    if "ERROR" not in res.stdout:
                        status = "OK"
                        msg = "/output/tch20_crt_production.mp4"
                    else:
                        msg = res.stderr

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"status": status, "video_url": msg}, ensure_ascii=False).encode("utf-8"))
        else:
            super().do_GET()

if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8080), TCH20Handler)
    print("[+] Сервер узла TCH-20 запущен на http://localhost:8080")
    server.serve_forever()
