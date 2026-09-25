#!/bin/bash
# 1. Проверка API Gateway 9007
if ! curl -s --max-time 2 http://127.0.0.1:9007/ >/dev/null 2>&1; then
    pkill -9 -f "openai_gateway.py" 2>/dev/null
    nohup python3 -u ~/AntiVavilon/scripts/openai_gateway.py > ~/AntiVavilon/logs/gateway_openai.log 2>&1 &
fi

# 2. Проверка Web 5174
if ! curl -s --max-time 2 http://127.0.0.1:5174/ >/dev/null 2>&1; then
    pkill -9 -f "5174" 2>/dev/null
    nohup python3 -m http.server 5174 --directory ~/AntiVavilon/public > ~/AntiVavilon/logs/webapp_public.log 2>&1 &
fi

# 3. Проверка Telegram Remote
if ! pgrep -f "telegram_remote.py" >/dev/null 2>&1; then
    nohup python3 -u ~/AntiVavilon/scripts/telegram_remote.py > ~/AntiVavilon/logs/tg_remote.log 2>&1 &
fi

# 4. TRON Watcher — ДЕАКТИВИРОВАН В РАМКАХ ONE PAYMENT STATE MACHINE
# if ! pgrep -f "tron_watcher.py" >/dev/null 2>&1; then
#     nohup python3 -u ~/AntiVavilon/tron_watcher.py > ~/AntiVavilon/logs/tron_watcher.log 2>&1 &
# fi
