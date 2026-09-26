#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$DIR"

mkdir -p var/run var/logs
PID_FILE="$DIR/var/run/tch20_telegram_poller.pid"
LOG_FILE="$DIR/var/logs/telegram_poller.log"

if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE" 2>/dev/null || true)
    if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
        echo "[!] Telegram Poller уже запущен (PID $PID)."
        exit 1
    else
        rm -f "$PID_FILE"
    fi
fi

export PYTHONPATH="$DIR:$PYTHONPATH"

echo "[*] Запуск Telegram Poller (модульный режим)..."
nohup python3 -u -m telegram_tch20_v2.poller >> "$LOG_FILE" 2>&1 &
NEW_PID=$!

echo "[+] Telegram Poller запущен с PID $NEW_PID. Лог: $LOG_FILE"
