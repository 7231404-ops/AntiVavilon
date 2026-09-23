#!/data/data/com.termux/files/usr/bin/bash
LOG_FILE="$HOME/AntiVavilon/gateway.log"
MAX_SIZE=3145728 # 3 MB

if [ -f "$LOG_FILE" ]; then
    SIZE=$(stat -c%s "$LOG_FILE" 2>/dev/null || stat -f%z "$LOG_FILE" 2>/dev/null || echo 0)
    if [ "$SIZE" -gt "$MAX_SIZE" ]; then
        tail -n 1000 "$LOG_FILE" > "$LOG_FILE.tmp"
        mv "$LOG_FILE.tmp" "$LOG_FILE"
        echo "[$(date)] Log rotated to last 1000 lines" >> "$HOME/AntiVavilon/rotate.log"
    fi
fi
