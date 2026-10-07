#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import http.server
import socketserver
import sqlite3
import shutil
import socket
from pathlib import Path

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "core/state.db"

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

class DashboardHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return  # Отключаем лишний мусор в лог

    def do_GET(self):
        events_cnt = audit_cnt = tasks_cnt = published_cnt = 0
        recent_events = []
        recent_tasks = []
        recent_audit = []

        if DB_PATH.exists():
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                cur = conn.cursor()
                try:
                    cur.execute("SELECT COUNT(*) FROM events"); events_cnt = cur.fetchone()[0]
                    cur.execute("SELECT COUNT(*) FROM audit_chain"); audit_cnt = cur.fetchone()[0]
                    cur.execute("SELECT COUNT(*) FROM tasks"); tasks_cnt = cur.fetchone()[0]
                    cur.execute("SELECT COUNT(*) FROM published_events"); published_cnt = cur.fetchone()[0]

                    cur.execute("SELECT id, topic, processed, created_at FROM events ORDER BY id DESC LIMIT 5")
                    recent_events = [dict(r) for r in cur.fetchall()]

                    cur.execute("SELECT id, task_name, status, updated_at FROM tasks ORDER BY updated_at DESC LIMIT 5")
                    recent_tasks = [dict(r) for r in cur.fetchall()]

                    cur.execute("SELECT seq, entry_type, hash, timestamp FROM audit_chain ORDER BY seq DESC LIMIT 5")
                    recent_audit = [dict(r) for r in cur.fetchall()]
                except Exception:
                    pass

        total, used, free = shutil.disk_usage(Path.home())
        free_gb = round(free / (1024 ** 3), 2)

        def render_rows(rows, cols):
            if not rows:
                return "<tr><td colspan='4' style='color:#8b949e;'>Нет данных</td></tr>"
            html = ""
            for r in rows:
                html += "<tr>" + "".join(f"<td>{r.get(c, '')}</td>" for c in cols) + "</tr>"
            return html

        events_html = render_rows(recent_events, ["id", "topic", "processed", "created_at"])
        tasks_html = render_rows(recent_tasks, ["id", "task_name", "status", "updated_at"])
        
        audit_items = ""
        for a in recent_audit:
            audit_items += f"<div class='mono'>#{a['seq']} [{a['timestamp']}] <b>{a['entry_type']}</b> &rarr; <code>{a['hash'][:14]}...</code></div>"
        if not audit_items:
            audit_items = "<div style='color:#8b949e;'>Цепочка пуста</div>"

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Citadel A18 // Operator Console</title>
    <style>
        body {{ background:#0d1117; color:#c9d1d9; font-family:monospace; margin:0; padding:16px; }}
        h1 {{ color:#58a6ff; font-size:18px; margin:0 0 12px 0; }}
        .grid {{ display:grid; grid-template-columns: repeat(auto-fit, minmax(110px, 1fr)); gap:10px; margin-bottom:14px; }}
        .card {{ background:#161b22; border:1px solid #30363d; border-radius:6px; padding:10px; }}
        .value {{ font-size:20px; color:#3fb950; font-weight:bold; margin-top:4px; }}
        .section {{ background:#161b22; border:1px solid #30363d; border-radius:6px; padding:12px; margin-bottom:12px; }}
        h2 {{ color:#79c0ff; font-size:13px; margin:0 0 8px 0; text-transform:uppercase; }}
        table {{ width:100%; border-collapse:collapse; font-size:11px; }}
        th, td {{ text-align:left; padding:5px 6px; border-bottom:1px solid #21262d; }}
        th {{ color:#8b949e; }}
        .mono {{ font-size:11px; padding:4px 0; border-bottom:1px solid #21262d; }}
        code {{ color:#e3b341; }}
    </style>
</head>
<body>
    <h1>CITADEL A18 &bull; УЗЕЛ ТЧ-20 КОСТАНАЙ</h1>

    <div class="grid">
        <div class="card"><b>EVENTS</b><div class="value">{events_cnt}</div></div>
        <div class="card"><b>AUDIT</b><div class="value">{audit_cnt}</div></div>
        <div class="card"><b>TASKS</b><div class="value">{tasks_cnt}</div></div>
        <div class="card"><b>PUBLISHED</b><div class="value">{published_cnt}</div></div>
        <div class="card"><b>DISK FREE</b><div class="value">{free_gb} GB</div></div>
    </div>

    <div class="section">
        <h2>Последние события (Event Bus)</h2>
        <table>
            <tr><th>ID</th><th>Топик</th><th>ACK</th><th>Время</th></tr>
            {events_html}
        </table>
    </div>

    <div class="section">
        <h2>Жизненный цикл задач (Tasks)</h2>
        <table>
            <tr><th>Task ID</th><th>Имя задачи</th><th>Статус</th><th>Обновлено</th></tr>
            {tasks_html}
        </table>
    </div>

    <div class="section">
        <h2>Цепочка аудита (SHA-256 Ledger)</h2>
        {audit_items}
    </div>
</body>
</html>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

def find_free_port():
    for p in [8090, 8091, 8092, 8085, 9090]:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", p))
                return p
            except OSError:
                continue
    return 8090

if __name__ == "__main__":
    port = find_free_port()
    with ReusableTCPServer(("127.0.0.1", port), DashboardHandler) as httpd:
        Path(BASE_DIR / "logs/current_web_port.txt").write_text(str(port))
        print(f"[+] Web-пульт успешно запущен: http://127.0.0.1:{port}")
        httpd.serve_forever()
