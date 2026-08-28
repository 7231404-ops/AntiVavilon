#!/bin/bash
echo "============================================================"
echo "    A18.SYSTEMS SOVEREIGN ORACLE — SYSTEM LAUNCHER v0.8    "
echo "============================================================"

# 1. Проверка манифеста
echo "🔍 Проверка целостности компонентов..."
sha256sum -c MULTI_DOMAIN_INTEGRATION_MANIFEST.sha256 --status
if [ $? -eq 0 ]; then
    echo "✅ Манифест целостности: 100% OK"
else
    echo "⚠️ ВНИМАНИЕ: Обнаружены изменения в файлах проекта!"
fi

# 2. Экспорт токена
export BOT_TOKEN=$(grep -oP '(?<=BOT_TOKEN = ")[^"]*' bot.py 2>/dev/null || echo "")

# 3. Перезапуск фонового процесса A18 RAG RADAR на порту 8501
pkill -f "python3 app.py" 2>/dev/null
nohup python3 app.py > app.log 2>&1 &
APP_PID=$!

sleep 1

echo "============================================================"
echo "🚀 Сервис успешно запущен!"
echo "------------------------------------------------------------"
echo "• API Status:     http://127.0.0.1:8501/"
echo "• Webhook Endpoint: http://127.0.0.1:8501/webhook"
echo "• Audit DB:       a18_audit_log.db (SQLite Active)"
echo "• PID:            $APP_PID"
echo "============================================================"
