#!/data/data/com.termux/files/usr/bin/bash
export PREFIX=/data/data/com.termux/files/usr
export PATH=$PREFIX/bin:$PATH
export HOME=/data/data/com.termux/files/home
cd "$HOME/AntiVavilon"

LOG="$HOME/AntiVavilon/logs/stream_server.log"
LOCK="$HOME/AntiVavilon/data/stream_server.lock"
mkdir -p "$HOME/AntiVavilon/data" "$HOME/AntiVavilon/logs"

echo "[$(date)] === wrapper try start ===" >> "$LOG"

if command -v flock >/dev/null 2>&1; then
    exec 9>"$LOCK"
    if ! flock -n 9; then
        echo "[$(date)] Другой экземпляр уже работает — выходим" >> "$LOG"
        exit 0
    fi
fi

echo "[$(date)] Lock acquired, wrapper running" >> "$LOG"

while true; do
    if pgrep -f "radio_stream_server.py" > /dev/null; then
        echo "[$(date)] radio_stream_server уже работает, ждём" >> "$LOG"
        sleep 15
        continue
    fi

    echo "[$(date)] Starting radio_stream_server.py..." >> "$LOG"
    python3 "$HOME/AntiVavilon/scripts/radio_stream_server.py" >> "$LOG" 2>&1
    EXIT=$?
    echo "[$(date)] Server died (exit $EXIT), restart in 10s..." >> "$LOG"
    sleep 10
done
