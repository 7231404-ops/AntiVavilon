#!/bin/bash

# A18.OS Sovereign Watchdog v1.0
# Маяк для демона runit
SERVICE_NAME="radio102"
SCRIPT_PATH="$HOME/AntiVavilon/modules/radio102/watchdog/radio102_watchdog.sh"
PID_FILE="$HOME/AntiVavilon/modules/radio102/icecast.pid"

echo "[$(date)] Наблюдение за $SERVICE_NAME..."

while true; do
    ~/AntiVavilon/modules/radio102/health/radio102_watchdog_tick.sh || true
    # Проверяем, жив ли процесс по PID-файлу
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ! kill -0 "$PID" 2>/dev/null; then
            echo "[$(date)] Процесс $SERVICE_NAME (PID $PID) упал! Запускаю перезагрузку..."
            bash "$SCRIPT_PATH"
        fi
    else
        echo "[$(date)] PID-файл не найден! Запускаю инициализацию..."
        bash "$SCRIPT_PATH"
    fi
    sleep 10
done
