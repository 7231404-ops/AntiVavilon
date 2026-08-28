# 1. Жестко завершаем старые процессы
pkill -f "python app.py" 2>/dev/null
pkill -f "python bot.py" 2>/dev/null
pkill -f "a18_remote_daemon.py" 2>/dev/null
sleep 2

# 2. Проверяем, что порт 8501 свободен
lsof -i :8501 || echo "✅ Порт 8501 свободен"

# 3. Полностью пересоздаём app.py (гарантия, что эндпоинты / и /health на месте)
cat > app.py << 'EOF'
import json
import os
from pathlib import Path
from flask import Flask, jsonify, render_template_string

# ==========================================
# 1. ЗАГРУЗКА ПРАВИЛ (CORE LOGIC)
# ==========================================
rules = []
RULES_PATH = Path("rules/frozen_rules_v1.json")

try:
    if RULES_PATH.exists():
        with open(RULES_PATH, "r", encoding="utf-8") as f:
            rules = json.load(f).get("rules", [])
    else:
        print(f"⚠️ Предупреждение: Файл правил не найден по пути {RULES_PATH}")
except Exception as e:
    print(f"❌ Ошибка при загрузке правил: {e}")

# ==========================================
# 2. ИНИЦИАЛИЗАЦИЯ FLASK
# ==========================================
app = Flask(__name__)

# ==========================================
# 3. ЭНДПОИНТЫ
# ==========================================
@app.route("/", methods=["GET"])
def index():
    html = """
    <!DOCTYPE html>
    <html>
    <head><title>A18 RAG RADAR</title></head>
    <body>
        <h1>🚀 A18 RAG RADAR</h1>
        <p>Режим: <b>РЕАЛЬНЫЕ ПРАВИЛА</b></p>
        <p>Загружено правил: <b>{rules_count}</b></p>
        <p><i>Демо-стенд для тестирования RAG системы КТЖ.</i></p>
    </body>
    </html>
    """.format(rules_count=len(rules))
    return render_template_string(html), 200

@app.route("/health", methods=["GET"])
def health():
    return {
        "service": "A18.OS RAG RADAR",
        "status": "healthy",
        "mode": "REAL / FROZEN",
        "rules": len(rules)
    }, 200

# ==========================================
# 4. ТОЧКА ВХОДА И ЗАПУСК
# ==========================================
if __name__ == "__main__":
    print(f"✅ Загружено {len(rules)} правил из rules/frozen_rules_v1.json")
    print("🚀 A18 RAG RADAR запущен.")
    print("🔒 Режим: РЕАЛЬНЫЕ ПРАВИЛА")
    print(f"📋 Загружено правил: {len(rules)}")
    app.run(host="0.0.0.0", port=8501)
EOF

# 4. Запускаем веб-сервер в фоне
nohup python -u app.py > app.log 2>&1 &
sleep 3

# 5. Проверяем локальный веб-сервер
echo "===== LOCAL HEALTH ====="
curl -sS http://127.0.0.1:8501/health || echo "❌ Ошибка запуска Flask (смотри app.log)"

# 6. Запускаем демон
nohup python3 ~/AntiVavilon/a18_remote_daemon.py > ~/AntiVavilon/daemon.log 2>&1 &
sleep 1

# 7. Исправляем токен в боте (если вы его ещё не вставили)
if grep -q "ВАШ_ТОКЕН_ОТ_BOTFATHER" bot.py; then
    echo "⚠️ ВНИМАНИЕ: В bot.py всё ещё стоит заглушка токена."
    echo "❗ Вставьте реальный токен вручную через: nano bot.py"
else
    echo "✅ Токен в bot.py выглядит заменённым. Запускаем бота."
    nohup python -u bot.py > bot.log 2>&1 &
    sleep 2
fi

# 8. Проверяем статусы
echo "==================================="
echo "🌐 WEB STATUS (PUBLIC):"
curl -sS -o /dev/null -w "HTTP %{http_code}\n" https://radar.a18.systems/
echo "🤖 BOT STATUS:"
pgrep -af "python.*bot.py" || echo "⚠️ Бот не запущен"
echo "⚙️ DEMON STATUS:"
pgrep -af "a18_remote_daemon.py" || echo "⚠️ Демон не запущен"
echo "==================================="
