#!/bin/bash
termux-wake-lock

LOG_DIR="$HOME/AntiVavilon/logs"
LOG_FILE="$LOG_DIR/watchdog.log"
mkdir -p "$LOG_DIR"

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"; }

send_tg() {
    local text="$1"
    if [ -f "$HOME/.bot_token" ] && [ -f "$HOME/.bot_chat_id" ]; then
        local token=$(cat "$HOME/.bot_token" | tr -d '\n\r ')
        local chat_id=$(cat "$HOME/.bot_chat_id" | tr -d '\n\r ')
        if [ -n "$token" ] && [ -n "$chat_id" ]; then
            curl -s -X POST "https://api.telegram.org/bot${token}/sendMessage" \
                -d "chat_id=${chat_id}" \
                -d "text=${text}" > /dev/null 2>&1
        fi
    fi
}

rotate_logs() {
    for f in "$LOG_DIR"/*.log; do
        if [ -f "$f" ]; then
            local size=$(wc -c < "$f" 2>/dev/null || echo 0)
            if [ "$size" -gt 2097152 ]; then # 2 MB
                tail -n 1000 "$f" > "${f}.tmp" && mv "${f}.tmp" "$f"
                log "🧹 [LOGROTATE] Лог $f обрезан до последних 1000 строк."
            fi
        fi
    done
}

log "🚀 Сторож вещательного узла (tmux + Live Broadcaster) активен."

LAST_HOUR=-1

while true; do
    rotate_logs

    # 1. Проверка сессии радио-монолита
    if ! tmux has-session -t radio 2>/dev/null; then
        log "⚠️ [ALERT] Сессия tmux 'radio' упала! Перезапуск..."
        pkill -9 -f "ffmpeg"
        tmux new-session -d -s radio "python3 $HOME/AntiVavilon/radio_all_in_one.py"
        sleep 2
        send_tg "🚨 [ALERT] Вещательный сервер перезапущен в tmux!"
    fi

    # 2. Проверка сессии SSH-туннеля
    if ! tmux has-session -t tunnel 2>/dev/null; then
        log "⚠️ [ALERT] Сессия tmux 'tunnel' упала! Запуск SSH-туннеля..."
        tmux new-session -d -s tunnel "ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -R 80:localhost:8888 nokey@localhost.run > $LOG_DIR/tunnel.log 2>&1"
        sleep 6
        NEW_URL=$(grep -Eo 'https://[a-zA-Z0-9-]+\.lhr\.life' "$LOG_DIR/tunnel.log" | tail -n 1)
        if [ -n "$NEW_URL" ]; then
            log "🌐 [OK] Новый адрес эфира: $NEW_URL"
            send_tg "🌐 Радио-102 онлайн!%0AЭфир: ${NEW_URL}"
        fi
    fi

    # 3. Ежечасный синтез свежей сводки погоды и времени
    CURRENT_HOUR=$(date '+%H')
    if [ "$CURRENT_HOUR" != "$LAST_HOUR" ]; then
        log "🎙️ [LIVE] Запуск ежечасного синтеза погоды и времени..."
        python3 "$HOME/AntiVavilon/generate_live_news.py" >> "$LOG_FILE" 2>&1
        LAST_HOUR=$CURRENT_HOUR
    fi

    sleep 30
done
