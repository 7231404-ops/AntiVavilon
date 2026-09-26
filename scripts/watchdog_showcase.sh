#!/data/data/com.termux/files/usr/bin/bash
ROOT_DIR="$HOME/AntiVavilon"
PID_FILE="$ROOT_DIR/.bot_showcase.pid"
LOG_FILE="$ROOT_DIR/logs/bot_showcase.log"

cd "$ROOT_DIR" || exit 1

RUNNING=0
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
        RUNNING=1
    fi
fi

# Дополнительная проверка через pgrep, если PID-файл устарел
if [ "$RUNNING" -eq 0 ]; then
    PID=$(pgrep -f "commercial.gateway.bot_showcase")
    if [ -n "$PID" ]; then
        echo "$PID" > "$PID_FILE"
        RUNNING=1
    fi
fi

if [ "$RUNNING" -eq 0 ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [WATCHDOG] bot_showcase not running. Restarting..." >> "$LOG_FILE"
    nohup python3 -m commercial.gateway.bot_showcase >> "$LOG_FILE" 2>&1 &
    NEW_PID=$!
    echo "$NEW_PID" > "$PID_FILE"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [WATCHDOG] bot_showcase started with PID $NEW_PID" >> "$LOG_FILE"
fi
