#!/data/data/com.termux/files/usr/bin/bash

ROOT="$HOME/AntiVavilon"
WATCHDOG="$ROOT/modules/radio102/watchdog/radio102_watchdog.sh"
LOG="$ROOT/modules/radio102/watchdog/loop.log"

INTERVAL=60

echo "[$(date '+%Y-%m-%d %H:%M:%S')] RADIO102 WATCHDOG LOOP STARTED" >> "$LOG"

while true; do
    if [ -x "$WATCHDOG" ]; then
        "$WATCHDOG" >> "$LOG" 2>&1
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: watchdog not executable" >> "$LOG"
    fi

    sleep "$INTERVAL"
done
