#!/usr/bin/env bash
# A18 Watchdog: проверяет и перезапускает Foundation-компоненты
set -u

cd ~/AntiVavilon

HTTP_PID_FILE="data/http_api.pid"
TG_PID_FILE="data/telegram_poller.pid"

restart_http=false
restart_tg=false

if [ -f "$HTTP_PID_FILE" ]; then
    http_pid=$(cat "$HTTP_PID_FILE")
    if ! kill -0 "$http_pid" 2>/dev/null; then
        echo "[watchdog] HTTP API pid $http_pid dead, restarting..."
        restart_http=true
    fi
else
    echo "[watchdog] HTTP API pid file missing, restarting..."
    restart_http=true
fi

if [ -n "${A18_TELEGRAM_BOT_TOKEN:-}" ]; then
    if [ -f "$TG_PID_FILE" ]; then
        tg_pid=$(cat "$TG_PID_FILE")
        if ! kill -0 "$tg_pid" 2>/dev/null; then
            echo "[watchdog] Telegram Poller pid $tg_pid dead, restarting..."
            restart_tg=true
        fi
    else
        echo "[watchdog] Telegram Poller pid file missing, restarting..."
        restart_tg=true
    fi
else
    echo "[watchdog] A18_TELEGRAM_BOT_TOKEN not set, skipping Telegram Poller."
fi

if $restart_http || $restart_tg; then
    echo "[watchdog] Running launcher..."
    bash scripts/start_foundation.sh
else
    echo "[watchdog] All components alive."
fi
