#!/bin/bash
BASE_DIR=~/AntiVavilon
TOKEN="***REMOVED_A18_OLD_1***"
ADMIN_ID="1853566764"

# Захватываем блокировку сна Android
termux-wake-lock 2>/dev/null

send_tg_alert() {
    local text="$1"
    curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
        -d "chat_id=${ADMIN_ID}" \
        -d "text=${text}" \
        -d "parse_mode=HTML" > /dev/null 2>&1
}

while true; do
    # 1. Проверяем локальный ответ Витрины (порт 8888)
    HTTP_8888=$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 http://127.0.0.1:8888/)
    if [ "$HTTP_8888" != "200" ]; then
        echo "🚨 Сбой витрины 8888 (код $HTTP_8888). Поднимаем стек..."
        bash ~/start_lite.sh
        sleep 10
        continue
    fi

    # 2. Проверяем стример радио (порт 8767)
    HTTP_8767=$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 http://127.0.0.1:8767/stats)
    if [ "$HTTP_8767" != "200" ]; then
        echo "⚠️ Стример 8767 завис. Мягкий перезапуск..."
        pkill -9 -f "radio_streamer.py" 2>/dev/null
        python3 $BASE_DIR/radio_streamer.py > /dev/null 2>&1 &
    fi

    # 3. Проверяем Telegram-бота пульта
    if ! pgrep -f "a18_admin_bot.py" > /dev/null; then
        echo "⚠️ Бот управления упал. Поднимаем..."
        python3 $BASE_DIR/a18_admin_bot.py > /dev/null 2>&1 &
    fi

    # 4. Проверяем Cloudflare Tunnel
    if ! pgrep -f "cloudflared" > /dev/null; then
        echo "🚨 Туннель Cloudflare упал. Полный перезапуск с получением нового URL..."
        bash ~/start_lite.sh
        sleep 10
        continue
    fi

    # 5. Проверяем Cron
    if ! pgrep -f "crond" > /dev/null; then
        crond 2>/dev/null
    fi

    sleep 30
done
