#!/usr/bin/env bash
[ -f "$HOME/AntiVavilon/.control_channel.env" ] && export $(grep -v "^#" "$HOME/AntiVavilon/.control_channel.env" | xargs)
# A18 Watchdog: надёжный контроль процессов с защитой от подмены PID
set -u

cd ~/AntiVavilon

HTTP_PID_FILE="data/http_api.pid"
TG_PID_FILE="data/telegram_poller.pid"

restart_http=false
restart_tg=false

# Проверка HTTP API
if [ -f "$HTTP_PID_FILE" ]; then
    http_pid=$(cat "$HTTP_PID_FILE")
    if ! kill -0 "$http_pid" 2>/dev/null || ! grep -q "http_api" "/proc/$http_pid/cmdline" 2>/dev/null; then
        echo "[watchdog] HTTP API pid $http_pid dead/invalid, restarting..."
        restart_http=true
    fi
else
    echo "[watchdog] HTTP API pid file missing, restarting..."
    restart_http=true
fi

# Проверка Remote Bot
if [ -n "${TELEGRAM_BOT_TOKEN:-}" ]; then
    if [ -f "$TG_PID_FILE" ]; then
        tg_pid=$(cat "$TG_PID_FILE")
        if ! kill -0 "$tg_pid" 2>/dev/null || ! grep -q "remote_bot.py" "/proc/$tg_pid/cmdline" 2>/dev/null; then
            echo "[watchdog] Remote Bot pid $tg_pid dead/invalid, restarting..."
            restart_tg=true
        fi
    else
        echo "[watchdog] Remote Bot pid file missing, restarting..."
        restart_tg=true
    fi
else
    echo "[watchdog] TELEGRAM_BOT_TOKEN not set, skipping Remote Bot."
fi

# Реакция при падении
if $restart_http || $restart_tg; then
    echo "[watchdog] Anomalies detected. Running launcher..."
    bash scripts/start_foundation.sh
else
    echo "[watchdog] All components alive."
fi
