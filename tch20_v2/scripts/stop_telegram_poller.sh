#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PID_FILE="$DIR/var/run/tch20_telegram_poller.pid"

if [ ! -f "$PID_FILE" ]; then
    echo "[-] PID-файл не найден. Возможно, поллер не запущен."
    pkill -f "telegram_tch20_v2.poller" || true
    exit 0
fi

PID=$(cat "$PID_FILE")
if kill -0 "$PID" 2>/dev/null; then
    echo "[*] Остановка Telegram Poller (PID $PID)..."
    kill "$PID"
    sleep 1
    if kill -0 "$PID" 2>/dev/null; then
        kill -9 "$PID"
    fi
    rm -f "$PID_FILE"
    echo "[+] Процесс $PID остановлен."
else
    echo "[-] Процесс с PID $PID не найден. Очистка PID-файла."
    rm -f "$PID_FILE"
fi
