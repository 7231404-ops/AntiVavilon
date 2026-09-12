import json
import os
import requests
from pathlib import Path
from flask import Flask, jsonify, render_template_string, request

# =========================================================================
# 1. ИНИЦИАЛИЗАЦИЯ ЯДРА ORAСLE И ЗАГРУЗКА ПРАВИЛ
# =========================================================================
rules = []
BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "frozen_rules_v1.json"

try:
    if RULES_PATH.exists():
        with open(RULES_PATH, "r", encoding="utf-8") as f:
            rules = json.load(f).get("rules", [])
    else:
        print(f"⚠️ Предупреждение: Файл правил не найден по пути {RULES_PATH}")
except Exception as e:
    print(f"❌ Ошибка при загрузке правил: {e}")

# Инициализируем Evaluator Oracle v0.8 (единый экземпляр для всех запросов)
ORACLE_READY = False
oracle = None
try:
    from evaluator_v0_8 import EvaluatorOracle
    oracle = EvaluatorOracle()
    ORACLE_READY = True
except Exception as e:
    print(f"⚠️ Критическая ошибка при инициализации Oracle: {e}")

# =========================================================================
# 2. ИНИЦИАЛИЗАЦИЯ FLASK
# =========================================================================
app = Flask(__name__)

# Токен бота для Webhook
BOT_TOKEN = "***REMOVED_A18_OLD_1***"

# =========================================================================
# 3. ЭНДПОИНТЫ
# =========================================================================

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


@app.route("/evaluate", methods=["POST"])
def evaluate():
    if not ORACLE_READY or oracle is None:
        return {
            "status": "error",
            "error": "Evaluator Oracle is not ready"
        }, 503

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return {
            "status": "error",
            "error": "JSON body is required"
        }, 400

    query = payload.get("query", "")
    answer = payload.get("answer", "")

    if not isinstance(query, str) or not query.strip():
        return {
            "status": "error",
            "error": "Field 'query' is required"
        }, 400

    if not isinstance(answer, str) or not answer.strip():
        return {
            "status": "error",
            "error": "Field 'answer' is required"
        }, 400

    try:
        result = oracle.evaluate(query, answer)

        return {
            "status": "ok",
            "verdict": result.verdict.value,
            "reason": result.reason,
            "evidence_hash": result.evidence_hash
        }, 200

    except Exception as e:
        print(f"ERROR /evaluate: {e}")

        return {
            "status": "error",
            "error": "Oracle evaluation failed"
        }, 500


@app.route("/webhook", methods=["POST"])
def telegram_webhook():
    update = request.get_json()
    if not update:
        return "OK", 200

    message = update.get("message", {})
    text = message.get("text", "")
    chat_id = message.get("chat", {}).get("id", 0)

    if not text or not chat_id:
        return "OK", 200

    try:
        if ORACLE_READY and oracle:
            result = oracle.evaluate(text, "Ответ от A18 RAG RADAR")
            rag_result = (
                f"🤖 <b>Запрос:</b> {text}\n\n"
                f"📊 <b>Вердикт:</b> {result.verdict.value}\n"
                f"📝 <b>Обоснование:</b> {result.reason}\n"
                f"🔗 <b>Хеш:</b> {result.evidence_hash[:16]}..."
            )
        else:
            rag_result = f"⚠️ Запрос принят: {text}\n\n(Ошибка загрузки ядра Evaluator Oracle v0.8)"
    except Exception as e:
        rag_result = f"❌ Ошибка при обработке запроса в Oracle:\n{str(e)}"

    try:
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {"chat_id": chat_id, "text": rag_result, "parse_mode": "HTML"}
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        print(f"⚠️ Ошибка отправки ответа в Telegram: {e}")

    return "OK", 200

# =========================================================================
# 4. ТОЧКА ВХОДА И ЗАПУСК
# =========================================================================
if __name__ == "__main__":
    print(f"✅ Загружено {len(rules)} правил из {RULES_PATH}")
    print("🚀 A18 RAG RADAR запущен.")
    print("🔒 Режим: РЕАЛЬНЫЕ ПРАВИЛА")
    print(f"📋 Загружено правил: {len(rules)}")
    if ORACLE_READY:
        print("🧠 Ядро Evaluator Oracle v0.8 успешно инициализировано.")
    else:
        print("⚠️ Внимание: Ядро Oracle не загружено (работает в режиме заглушки).")
    app.run(host="0.0.0.0", port=8501)
