#!/bin/bash
BASE_DIR=~/AntiVavilon

# 1. Проверяем локальный ответ Витрины (8888)
HTTP_CODE_8888=$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 http://127.0.0.1:8888/)
if [ "$HTTP_CODE_8888" != "200" ]; then
    echo "⚠️ Витрина (8888) не отвечает (код $HTTP_CODE_8888). Перезапуск стека..."
    bash ~/start_lite.sh
    exit 0
fi

# 2. Проверяем локальный ответ Радио-стримера (8767)
HTTP_CODE_8767=$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 http://127.0.0.1:8767/stats)
if [ "$HTTP_CODE_8767" != "200" ]; then
    echo "⚠️ Стример (8767) завис. Перезапуск..."
    pkill -9 -f "radio_streamer.py" 2>/dev/null
    python3 $BASE_DIR/radio_streamer.py > /dev/null 2>&1 &
fi

# 3. Проверяем Telegram-бота (должен быть в процессах)
if ! pgrep -f "a18_admin_bot.py" > /dev/null; then
    echo "⚠️ Бот упал. Поднимаем..."
    python3 $BASE_DIR/a18_admin_bot.py > /dev/null 2>&1 &
fi

# 4. Проверяем Watchdog
if ! pgrep -f "a23_watcher.py" > /dev/null; then
    python3 $BASE_DIR/a23_watcher.py > /dev/null 2>&1 &
fi
