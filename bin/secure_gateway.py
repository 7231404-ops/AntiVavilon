#!/usr/bin/env python3
import http.server
import socketserver
import json
import sqlite3
import os
import subprocess

PORT = 9005
BASE_DIR = os.path.expanduser("~/AntiVavilon")
DB_FILE = os.path.join(BASE_DIR, "db", "subscribers.db")

os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
conn = sqlite3.connect(DB_FILE)
conn.execute("""
CREATE TABLE IF NOT EXISTS keys (
    sub_key TEXT PRIMARY KEY,
    owner TEXT,
    balance INT,
    status TEXT
)
""")
conn.execute("INSERT OR IGNORE INTO keys VALUES ('KST-777', 'Sergey_Petrovich', 100, 'active')")
conn.commit()
conn.close()


class StationGatewayHandler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, status_code, payload):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(payload, ensure_ascii=False).encode("utf-8"))

    def do_POST(self):
        content_len = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(content_len)
        try:
            req = json.loads(post_data.decode("utf-8"))
        except Exception:
            self._send_json(400, {"error": "Некорректный JSON"})
            return

        sub_key = req.get("sub_key")
        action = req.get("action")

        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("SELECT balance, status FROM keys WHERE sub_key = ?", (sub_key,))
        row = cursor.fetchone()

        if not row:
            conn.close()
            self._send_json(403, {"error": "Отказ: Недействительный код подписки"})
            return

        balance, status = row
        if status != "active" or balance <= 0:
            conn.close()
            self._send_json(402, {"error": "Отказ: Подписка истекла или исчерпан лимит"})
            return

        # --- сначала выполняем действие ---
        if action == "telemetry":
            resp = {
                "status": "OK",
                "station": "Kostanay_TCH20",
                "tracks": {"DEAD-1": "BUSY", "DEAD-2": "CLEAR", "SW-1": "DEAD-1"},
            }
        elif action == "play_signal":
            try:
                subprocess.run(
                    ["python3",
                     os.path.expanduser("~/AntiVavilon/bin/station_sound.py"),
                     "outro"],
                    check=True
                )
            except Exception as e:
                conn.close()
                self._send_json(500, {"error": f"Ошибка воспроизведения: {e}"})
                return
            resp = {
                "status": "EXECUTED",
                "event": "Сигнал стрелки воспроизведен",
            }
        else:
            conn.close()
            self._send_json(400, {"error": f"Неизвестное действие: {action}"})
            return

        # --- списание только после успеха ---
        cursor.execute(
            "UPDATE keys SET balance = balance - 1 WHERE sub_key = ?",
            (sub_key,)
        )
        conn.commit()
        remaining = balance - 1
        conn.close()

        resp["sub_balance_left"] = remaining
        self._send_json(200, resp)


if __name__ == "__main__":
    with socketserver.TCPServer(("", PORT), StationGatewayHandler) as httpd:
        print(f"[+] Суверенный шлюз TCH-20 запущен на порту {PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
