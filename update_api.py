import re

with open('/data/data/com.termux/files/home/AntiVavilon/tubeteika_web_radio.py', 'r', encoding='utf-8') as f:
    code = f.read()

# Врезаем API ручку для Chart.js перед /stream
api_code = """        if parsed == "/api/admin_stats":
            import json, sqlite3
            db_path = "/data/data/com.termux/files/home/AntiVavilon/tubeteika_admin.db"
            if not os.path.exists(db_path):
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b"{}"); return
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT strftime('%H', timestamp) as h, COUNT(*) FROM admin_actions WHERE date(timestamp)=date('now') GROUP BY h")
            data = dict(cursor.fetchall())
            conn.close()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))
            return

        if parsed == "/stream":"""

code = code.replace('        if parsed == "/stream":', api_code)

with open('/data/data/com.termux/files/home/AntiVavilon/tubeteika_web_radio.py', 'w', encoding='utf-8') as f:
    f.write(code)

print("✅ API /api/admin_stats успешно интегрировано в веб-сервер.")
