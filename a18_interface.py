# -*- coding: utf-8 -*-
from flask import Flask, jsonify, render_template_string, send_from_directory, request
import sqlite3
import os
from datetime import datetime
from a18_security import sanitize_input, is_spam

app = Flask(__name__, static_folder='public_passports')
DB_PATH = os.path.expanduser("~/AntiVavilon/data/mustang_depot.db")
LEADS_DB = os.path.expanduser("~/AntiVavilon/a18_leads.db")

def get_db_stats():
    if not os.path.exists(DB_PATH):
        return {"status": "NO_DB", "enterprises": 0}
    try:
        with sqlite3.connect(DB_PATH) as conn:
            c = conn.cursor()
            c.execute("SELECT COUNT(*) FROM enterprises")
            total = c.fetchone()[0]
            return {"status": "ONLINE", "enterprises": total}
    except Exception:
        return {"status": "ERROR", "enterprises": 0}

def get_leads_count():
    if not os.path.exists(LEADS_DB):
        return 0
    try:
        with sqlite3.connect(LEADS_DB) as conn:
            c = conn.cursor()
            c.execute("SELECT COUNT(*) FROM leads")
            return c.fetchone()[0]
    except Exception:
        return 0

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>A18 SUPER-MONOLITH DASHBOARD</title>
    <style>
        body { background: #0a0e17; color: #00ffcc; font-family: monospace; padding: 20px; }
        .card { background: #111b27; border: 1px solid #00ffcc; border-radius: 8px; padding: 15px; margin-bottom: 20px; }
        h1, h2 { color: #ff007f; text-shadow: 0 0 5px #ff007f; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 15px; }
        a { color: #00ffcc; font-weight: bold; text-decoration: none; }
        a:hover { color: #ff007f; }
        .laser-beam { height: 6px; background: #ff0055; margin: 8px 0; box-shadow: 0 0 10px #ff0055; border-radius: 3px; }
        .sec-badge { color: #00ff88; font-weight: bold; }
    </style>
</head>
<body>
    <h1>🎭 A18 EXECUTIVE SUPER-MONOLITH // CONTROL TOWER</h1>
    <div class="grid">
        <div class="card">
            <h2>🏬 ТЧЭ-20 & ПТЭ</h2>
            <p>Статус СУБД: <b id="db-status">...</b></p>
            <p>Объектов в матрице: <b id="db-enterprises">0</b></p>
        </div>
        <div class="card">
            <h2>📈 РЫНОК (0+0 => 1)</h2>
            <p>Алгоритм: <b>Ладовое Сжатие</b></p>
            <p>Защита ввода: <span class="sec-badge">🛡️ ACTIVE (Anti-SQLi)</span></p>
        </div>
        <div class="card">
            <h2>💼 B2B PASSPORTS & LEADS</h2>
            <p>Лидов: <b id="leads-count">0</b></p>
            <p>📂 <a href="/passports/passport_ktj.html" target="_blank">Паспорт КТЖ</a></p>
            <p>📂 <a href="/passports/passport_saryarka.html" target="_blank">Паспорт Сарыарка</a></p>
            <p>📂 <a href="/passports/passport_melkombinat.html" target="_blank">Паспорт Мелькомбинат</a></p>
        </div>
        <div class="card">
            <h2>🎸 ЛАЗЕРНЫЙ СИНТЕЗАТОР</h2>
            <p>Проекционная сетка: <b>АКТИВНА</b></p>
            <div class="laser-beam"></div>
            <div class="laser-beam"></div>
            <div class="laser-beam"></div>
        </div>
    </div>

    <script>
        async function loadStats() {
            try {
                const res = await fetch('/api/stats');
                const data = await res.json();
                document.getElementById('db-status').innerText = data.db.status;
                document.getElementById('db-enterprises').innerText = data.db.enterprises;
                document.getElementById('leads-count').innerText = data.leads;
            } catch (e) {
                console.error("Ошибка загрузки статистики:", e);
            }
        }
        loadStats();
    </script>
</body>
</html>
"""

@app.route('/')
@app.route('/dashboard')
def dashboard():
    return render_template_string(HTML_TEMPLATE)

@app.route('/passports/<path:filename>')
def serve_passport(filename):
    return send_from_directory('public_passports', filename)

@app.route('/api/stats')
def api_stats():
    # Проверка параметров на аномалии
    for key, val in request.args.items():
        if not sanitize_input(val) or is_spam(val):
            return jsonify({"status": "BLOCKED", "reason": "Security Trigger"}), 400

    return jsonify({
        "db": get_db_stats(),
        "leads": get_leads_count(),
        "security": "ACTIVE",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8766)
