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
            rules = json.load(f)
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

# Главная страница (демо-стенд)
@app.route("/", methods=["GET"])
def index():
    # Здесь можно вернуть ваш HTML интерфейс.
    # Для проверки работоспособности возвращаем простой HTML.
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

# Эндпоинт здоровья (Health Check)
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
    
    # Запускаем на всех интерфейсах (порт 8501)
    app.run(host="0.0.0.0", port=8501)
# 1. Убиваем старый Flask процесс
pkill -f "python app.py"

# 2. Принудительно удаляем старый файл
rm app.py

# 3. Создаем новый файл с финальным кодом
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
            rules = json.load(f)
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

# Главная страница (демо-стенд)
@app.route("/", methods=["GET"])
def index():
    # Здесь можно вернуть ваш HTML интерфейс.
    # Для проверки работоспособности возвращаем простой HTML.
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

# Эндпоинт здоровья (Health Check)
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
    
    # Запускаем на всех интерфейсах (порт 8501)
    app.run(host="0.0.0.0", port=8501)
EOF

# 4. Запускаем веб-сервер в фоне с правильным логированием
nohup python -u app.py > app.log 2>&1 &

# 5. Ждем 2 секунды и проверяем здоровье
sleep 2
echo "===== ПРОВЕРКА ЛОКАЛЬНОГО HEALTH ====="
curl http://127.0.0.1:8501/health

echo "===== ПРОВЕРКА ПУБЛИЧНОГО HEALTH (через cloudflare) ====="
curl https://radar.a18.systems/health
