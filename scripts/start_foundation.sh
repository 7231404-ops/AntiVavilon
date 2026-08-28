#!/usr/bin/env bash
set -euo pipefail

cd ~/AntiVavilon

HTTP_API_PID_FILE="data/http_api.pid"
TELEGRAM_POLLER_PID_FILE="data/telegram_poller.pid"

start_http_api() {
    if [ -f "$HTTP_API_PID_FILE" ] && kill -0 $(cat "$HTTP_API_PID_FILE") 2>/dev/null; then
        echo "HTTP API already running (pid $(cat "$HTTP_API_PID_FILE"))."
    else
        echo "Starting HTTP API..."
        nohup python core/interfaces/http_api.py > logs/http_api.out 2>&1 &
        echo $! > "$HTTP_API_PID_FILE"
        echo "HTTP API started (pid $!)."
    fi
}

start_telegram_poller() {
    if [ -n "${A18_TELEGRAM_BOT_TOKEN:-}" ]; then
        if [ -f "$TELEGRAM_POLLER_PID_FILE" ] && kill -0 $(cat "$TELEGRAM_POLLER_PID_FILE") 2>/dev/null; then
            echo "Telegram Poller already running (pid $(cat "$TELEGRAM_POLLER_PID_FILE"))."
        else
            echo "Starting Telegram Poller..."
            nohup python core/interfaces/telegram_poller.py > logs/telegram_poller.out 2>&1 &
            echo $! > "$TELEGRAM_POLLER_PID_FILE"
            echo "Telegram Poller started (pid $!)."
        fi
    else
        echo "A18_TELEGRAM_BOT_TOKEN not set, skipping Telegram Poller."
    fi
}

start_http_api
start_telegram_poller

echo ""
echo "Foundation components are running."
echo "HTTP API: http://localhost:8766"
echo ""
echo "To stop HTTP API: kill $(cat "$HTTP_API_PID_FILE" 2>/dev/null || echo 'N/A')"
echo "To stop Telegram Poller: kill $(cat "$TELEGRAM_POLLER_PID_FILE" 2>/dev/null || echo 'N/A')"
