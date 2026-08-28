#!/bin/bash
# Health Check для A18 OS — проверяет ключевые процессы и отправляет уведомление при сбое

LOG_FILE="storage/health_check.log"
TELEGRAM_TOKEN=$(grep -oP 'TELEGRAM_TOKEN=\K.*' .env.dispatcher 2>/dev/null || echo "YOUR_TOKEN_HERE")
CHAT_ID="1853566764"  # ваш CHAT_ID

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> $LOG_FILE
}

send_alert() {
    local message="$1"
    curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_TOKEN}/sendMessage" \
        -d "chat_id=${CHAT_ID}" \
        -d "text=🔴 *A18 OS Health Alert*\\n\\n${message}" \
        -d "parse_mode=Markdown" > /dev/null
}

# Проверяем процессы
check_process() {
    local name="$1"
    local cmd="$2"
    if ! pgrep -f "$cmd" > /dev/null; then
        log "❌ $name не запущен"
        send_alert "❌ *$name* не запущен!\\nПопытка перезапуска..."
        return 1
    else
        log "✅ $name работает"
        return 0
    fi
}

# Проверяем API (like_api)
check_api() {
    if curl -s -o /dev/null -w "%{http_code}" http://localhost:5001/likes?episode_id=default | grep -q "200"; then
        log "✅ API отвечает"
        return 0
    else
        log "❌ API не отвечает"
        send_alert "❌ *API* не отвечает на порту 5001!"
        return 1
    fi
}

# Проверяем доступность сайта
check_site() {
    if curl -s -o /dev/null -w "%{http_code}" https://a18-radio.surge.sh | grep -q "200"; then
        log "✅ Сайт доступен"
        return 0
    else
        log "❌ Сайт недоступен"
        send_alert "❌ *Сайт* https://a18-radio.surge.sh недоступен!"
        return 1
    fi
}

# Основной цикл
log "Запуск Health Check"

check_process "Основной бот" "telegram_core.py"
check_process "API лайков" "like_api.py"
check_process "Автоответчик" "a18_auto_reply.py"
check_process "Watchdog" "a18_watchdog.sh"
check_api
check_site

log "Проверка завершена"
