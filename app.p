from flask import Flask, request, render_template_string, send_file
import os
import json
import io
from datetime import datetime

app = Flask(__name__)

# --- ЗАГРУЗКА ПРАВИЛ ИЗ ФАЙЛА ---
RULES_FILE = "rules/frozen_rules_v1.json"
rules = []

if os.path.exists(RULES_FILE):
    try:
        with open(RULES_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            # Ожидаем формат {"rules": [...]}
            rules = data.get("rules", [])
        print(f"✅ Загружено {len(rules)} правил из {RULES_FILE}")
    except Exception as e:
        print(f"⚠️ Ошибка загрузки правил: {e}")
else:
    print(f"⚠️ Файл правил не найден: {RULES_FILE}")

# --- HTML-ШАБЛОН ИНТЕРФЕЙСА ---
HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>A18.OS | RAG RADAR</title>
    <style>
        body { background-color: #0b0e14; color: #c9d1d9; font-family: sans-serif; padding: 40px; display: flex; justify-content: center; }
        .container { max-width: 800px; width: 100%; }
        h1 { color: #00ffcc; }
        textarea { background: #161b22; border: 1px solid #30363d; color: #c9d1d9; width: 100%; padding: 15px; border-radius: 6px; min-height: 120px; }
        .btn { background: #00ffcc; border: none; color: #0b0e14; padding: 12px 30px; border-radius: 6px; width: 100%; cursor: pointer; }
        #result-box { margin-top: 25px; display: none; border-radius: 6px; padding: 20px; background: #161b22; border: 1px solid #30363d; }
        .verdict-pass { border-color: #00ffcc !important; }
        .verdict-fail { border-color: #ff6b6b !important; }
        .v-pass { color: #00ffcc; }
        .v-fail { color: #ff6b6b; }
        .rules-btn { background: transparent; border: 1px solid #30363d; color: #c9d1d9; padding: 8px 15px; border-radius: 4px; margin-top: 10px; cursor: pointer; }
        .rules-list { margin-top: 10px; padding: 10px; background: #0b0e14; border-left: 2px solid #556b7c; display: none; }
        .footer { margin-top: 40px; border-top: 1px solid #21262d; padding-top: 15px; display: flex; justify-content: space-between; font-size: 12px; color: #556b7c; }
        .mode-real { border: 1px solid #00ffcc; color: #00ffcc; padding: 2px 8px; border-radius: 4px; }
        .mode-sim { border: 1px solid #ffa500; color: #ffa500; padding: 2px 8px; border-radius: 4px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>⚙️ A18.OS | RAG RADAR</h1>
        <form method="POST" id="mainForm">
            <textarea name="query" placeholder="Введите запрос или текст для проверки по нормам..."></textarea>
            <button type="submit" class="btn">🔍 ЗАПУСТИТЬ ВЕРИФИКАЦИЮ</button>
        </form>

        <div id="result-box">
            <div class="v-title" id="verdictTitle">Ожидание...</div>
            <div class="v-details" id="verdictDetails"></div>

            {% if result.details %}
            <div style="margin-top: 15px;">
                <button class="rules-btn" onclick="toggleRules()">📋 Показать сработавшие правила</button>
                <div class="rules-list" id="rulesList">
                    <ul>
                    {% for rule in result.details %}
                        <li><strong>{{ rule.id }}</strong>: {{ rule.description }}</li>
                    {% endfor %}
                    </ul>
                </div>
            </div>
            {% endif %}

            {% if result.evidence_ok %}
            <div>
                <a href="/download_evidence" class="download-btn">📄 Скачать Акт проверки</a>
            </div>
            {% endif %}
        </div>

        <div class="footer">
            <span>Ядро: <span class="mode-real">РЕАЛЬНЫЕ ПРАВИЛА</span></span>
            <span>Суверенный Инженер A18.SYSTEMS</span>
        </div>
    </div>

    <script>
        function toggleRules() {
            var list = document.getElementById('rulesList');
            list.style.display = list.style.display === 'block' ? 'none' : 'block';
        }
        document.getElementById('mainForm').addEventListener('submit', function() {
            document.getElementById('result-box').style.display = 'none';
        });
    </script>
</body>
</html>
"""

# --- ОБРАБОТКА ЗАПРОСОВ ---
@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    if request.method == "POST":
        query = request.form.get("query")
        if query and query.strip():
            try:
                # Поиск совпадений по ключевым словам
                matched_rules = []
                for rule in rules:
                    keywords = rule.get("keywords", [])
                    if any(kw.lower() in query.lower() for kw in keywords):
                        matched_rules.append(rule)

                if matched_rules:
                    result = {
                        "verdict": "⛔ ОБНАРУЖЕНО НАРУШЕНИЕ",
                        "detail": f"Найдено {len(matched_rules)} совпадений с нормативными правилами.",
                        "details": matched_rules,
                        "overall": "FAIL",
                        "evidence_ok": False
                    }
                else:
                    result = {
                        "verdict": "✅ СООТВЕТСТВУЕТ НОРМАМ",
                        "detail": "Нарушений не обнаружено.",
                        "details": [],
                        "overall": "PASS",
                        "evidence_ok": False
                    }
            except Exception as e:
                result = {
                    "verdict": "⚠️ КРИТИЧЕСКАЯ ОШИБКА",
                    "detail": f"Ошибка: {str(e)}",
                    "details": [],
                    "overall": "FAIL",
                    "evidence_ok": False
                }
    return render_template_string(HTML, result=result)

# --- СКАЧИВАНИЕ АКТА (заглушка) ---
@app.route("/download_evidence")
def download_evidence():
    act_data = {
        "timestamp": datetime.now().isoformat(),
        "status": "UNAUTHORIZED",
        "message": "Модуль генерации актов не подключен."
    }
    json_data = json.dumps(act_data, indent=4, ensure_ascii=False)
    return send_file(
        io.BytesIO(json_data.encode('utf-8')),
        as_attachment=True,
        download_name='a18_evidence_act.json',
        mimetype='application/json'
    )

# --- ЗАПУСК ---
if __name__ == "__main__":
    print("🚀 A18 RAG RADAR запущен.")
    print("🔒 Режим: РЕАЛЬНЫЕ ПРАВИЛА")
    print(f"📋 Загружено правил: {len(rules)}")
    app.run(host="0.0.0.0", port=8501)
