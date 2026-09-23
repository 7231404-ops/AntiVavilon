#!/data/data/com.termux/files/usr/bin/bash
LOG="$HOME/AntiVavilon/monitor.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

echo "===== $TIMESTAMP =====" >> "$LOG"

# 1. Проверка локального шлюза
LOCAL_CODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 5 http://127.0.0.1:9005/v1/models -H "Authorization: Bearer promo_f1f69d")
LOCAL_TIME=$(curl -s -o /dev/null -w "%{time_total}" --max-time 5 http://127.0.0.1:9005/v1/models -H "Authorization: Bearer promo_f1f69d")
echo "Локальный шлюз: HTTP $LOCAL_CODE, задержка ${LOCAL_TIME}s" >> "$LOG"

# 2. Проверка публичного API
PUB_CODE=$(curl -s -o /dev/null -w "%{http_code}" --max-time 10 "https://api.a18.systems/v1/models" -H "Authorization: Bearer promo_f1f69d")
PUB_TIME=$(curl -s -o /dev/null -w "%{time_total}" --max-time 10 "https://api.a18.systems/v1/models" -H "Authorization: Bearer promo_f1f69d")
echo "Публичный API: HTTP $PUB_CODE, задержка ${PUB_TIME}s" >> "$LOG"

# 3. Статус процессов
if pgrep -f "ai_gateway.py" > /dev/null; then
    echo "Gateway: ACTIVE" >> "$LOG"
else
    echo "Gateway: DOWN" >> "$LOG"
fi
if pgrep -f "cloudflared tunnel" > /dev/null; then
    echo "Tunnel: ACTIVE" >> "$LOG"
else
    echo "Tunnel: DOWN" >> "$LOG"
fi

# 4. Алерт при ошибках (код не 200)
if [ "$PUB_CODE" != "200" ] || [ "$LOCAL_CODE" != "200" ]; then
    echo "⚠️ АЛЕРТ: Обнаружен сбой в $TIMESTAMP (Local=$LOCAL_CODE, Public=$PUB_CODE)" >> "$LOG"
    # Раскомментируйте для Telegram-уведомления (замените токен и chat_id)
    # curl -s -X POST "https://api.telegram.org/bot<ТОКЕН>/sendMessage" -d chat_id=<ID> -d text="⚠️ Anti-Vavilon: сбой в $TIMESTAMP"
fi

# 5. Ротация лога, чтобы не разрастался (храним последние 1000 строк)
tail -n 1000 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
