#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import http.server
import socketserver
import sqlite3
import shutil

from pathlib import Path

PORT = 8080

BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "core/state.db"


class DashboardHandler(http.server.BaseHTTPRequestHandler):

    def do_GET(self):

        events = 0
        audit = 0
        tasks = 0
        published = 0

        if DB_PATH.exists():
            with sqlite3.connect(DB_PATH) as conn:
                cur = conn.cursor()

                cur.execute("SELECT COUNT(*) FROM events")
                events = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM audit_chain")
                audit = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM tasks")
                tasks = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM published_events")
                published = cur.fetchone()[0]

        total, used, free = shutil.disk_usage(Path.home())

        free_gb = round(free / (1024 ** 3), 2)

        html = f"""
        <html>
        <head>
            <meta charset="utf-8">
            <title>Citadel A18</title>
            <style>
                body {{
                    background:#0d1117;
                    color:#c9d1d9;
                    font-family:monospace;
                    padding:20px;
                }}

                .card {{
                    background:#161b22;
                    border:1px solid #30363d;
                    border-radius:8px;
                    padding:15px;
                    margin-bottom:10px;
                }}

                h1 {{
                    color:#58a6ff;
                }}

                .value {{
                    font-size:24px;
                    color:#3fb950;
                }}
            </style>
        </head>
        <body>

        <h1>CITADEL A18</h1>

        <div class="card">
            <b>EVENTS</b><br>
            <div class="value">{events}</div>
        </div>

        <div class="card">
            <b>AUDIT</b><br>
            <div class="value">{audit}</div>
        </div>

        <div class="card">
            <b>TASKS</b><br>
            <div class="value">{tasks}</div>
        </div>

        <div class="card">
            <b>PUBLISHED</b><br>
            <div class="value">{published}</div>
        </div>

        <div class="card">
            <b>FREE DISK</b><br>
            <div class="value">{free_gb} GB</div>
        </div>

        </body>
        </html>
        """

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

        self.wfile.write(html.encode("utf-8"))


if __name__ == "__main__":
    with socketserver.TCPServer(("0.0.0.0", PORT), DashboardHandler) as httpd:
        print(f"[+] Dashboard started: http://127.0.0.1:{PORT}")
        httpd.serve_forever()
