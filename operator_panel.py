import os, sys, sqlite3
from flask import Flask, render_template_string, redirect, url_for, request

sys.path.append(os.path.expanduser('~/AntiVavilon'))
import leads_repository as repo

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AntiVavilon // Панель Оператора</title>
    <style>
        body { background: #0a0f0d; color: #00ff66; font-family: monospace; padding: 15px; margin: 0; }
        h2 { border-bottom: 1px solid #00ff66; padding-bottom: 8px; margin-top: 0; }
        .summary-box { display: flex; gap: 10px; margin-bottom: 20px; flex-wrap: wrap; }
        .card { background: #111a15; border: 1px solid #00ff66; padding: 10px; border-radius: 4px; min-width: 90px; text-align: center; }
        .card-num { font-size: 22px; font-weight: bold; color: #fff; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }
        th, td { border: 1px solid #1a3322; padding: 8px; text-align: left; }
        th { background: #14261b; color: #73e6a0; }
        tr:nth-child(even) { background: #0d1712; }
        .badge { padding: 2px 6px; border-radius: 3px; font-weight: bold; font-size: 11px; }
        .badge-won { background: #005522; color: #73ffaa; }
        .badge-ok { background: #003366; color: #66b2ff; }
        .badge-offer { background: #665500; color: #ffeb66; }
        .badge-fail { background: #550000; color: #ff7373; }
        .btn { background: #00ff66; color: #000; text-decoration: none; padding: 4px 8px; border-radius: 3px; font-weight: bold; display: inline-block; }
        .btn-wa { background: #25d366; color: #fff; }
    </style>
</head>
<body>
    <h2>⚡ ANTIVAVILON // ПАНЕЛЬ ОПЕРАТОРА</h2>
    
    <div class="summary-box">
        {% for status, count in summary.items() %}
        <div class="card">
            <div>{{ status }}</div>
            <div class="card-num">{{ count }}</div>
        </div>
        {% endfor %}
    </div>

    <h3>Реестр контактов (SQLite)</h3>
    <table>
        <tr>
            <th>Компания</th>
            <th>Контакт</th>
            <th>Статус</th>
            <th>Действие</th>
        </tr>
        {% for row in leads %}
        <tr>
            <td><b>{{ row['company'] }}</b></td>
            <td>@{{ row['telegram_nick'] }}</td>
            <td>
                {% if row['status'] == 'closed_won' %}<span class="badge badge-won">WON</span>
                {% elif row['status'] == 'sent_ok' %}<span class="badge badge-ok">SENT_OK</span>
                {% elif row['status'] == 'sent_offer' %}<span class="badge badge-offer">QUEUE</span>
                {% else %}<span class="badge badge-fail">{{ row['status'] }}</span>
                {% endif %}
            </td>
            <td>
                <a class="btn btn-wa" href="https://wa.me/?text=Добрый%20день,%20демо%20ТЧ-20:%20https://antivavilon-sap.surge.sh/executive_summary.html" target="_blank">WA</a>
            </td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""

def get_all_leads():
    db_path = getattr(repo, 'DB_PATH', os.path.expanduser('~/AntiVavilon/antivavilon.db'))
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM leads ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows

@app.route('/')
def index():
    summary = repo.get_leads_summary()
    leads = get_all_leads()
    return render_template_string(HTML, summary=summary, leads=leads)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8080)
