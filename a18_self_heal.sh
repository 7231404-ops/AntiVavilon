#!/bin/bash

BASE="$HOME/AntiVavilon"
LOG="$BASE/data/self_heal.log"
mkdir -p "$BASE/data"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" >> "$LOG"
}

# 1. Проверка и автовосстановление Telegram-бота
if ! pgrep -f "telegram_core.py" > /dev/null; then
    log "⚠️ WARN: Telegram bot downed. Restarting..."
    cd "$BASE" && nohup python3 telegram_core.py >> "$BASE/data/bot.log" 2>&1 &
    log "✅ RECOVERED: Telegram bot restarted."
fi

# 2. Проверка и автовосстановление Streamlit
if ! pgrep -f "streamlit" > /dev/null; then
    log "⚠️ WARN: Streamlit Dashboard downed. Restarting..."
    cd "$BASE" && nohup streamlit run dashboard.py --server.port 8501 --server.headless true >> "$BASE/data/dashboard.log" 2>&1 &
    log "✅ RECOVERED: Streamlit Dashboard restarted."
fi

# 3. Проверка и автовосстановление Cloudflare Tunnel
if ! pgrep -f "cloudflared" > /dev/null; then
    log "⚠️ WARN: Cloudflare Tunnel downed. Restarting..."
    nohup cloudflared tunnel --url http://localhost:8501 >> "$BASE/data/cloudflare.log" 2>&1 &
    log "✅ RECOVERED: Cloudflare Tunnel restarted."
fi

# 4. Контроль оперативной памяти (Очистка при переполнении)
FREE_MEM=$(free -m | awk '/^Mem:/{print $7}')
if [ "$FREE_MEM" -lt 100 ]; then
    log "🚨 CRITICAL: Low memory ($FREE_MEM MB). Clearing Python caches..."
    find "$BASE" -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null
fi

# 5. Контроль температуры батареи
if command -v termux-battery-status > /dev/null; then
    TEMP=$(termux-battery-status | grep -o '"temperature": [0-9.]*' | awk '{print $2}')
    if [ -n "$TEMP" ]; then
        # Температура отдается в десятых долях градуса (например, 385 = 38.5°C)
        TEMP_C=$(echo "scale=1; $TEMP / 10" | bc 2>/dev/null || echo "30")
        if [ "${TEMP_C%.*}" -ge 45 ]; then
            log "🚨 OVERHEAT WARNING: Battery temperature is ${TEMP_C}°C!"
        fi
    fi
fi
