#!/data/data/com.termux/files/usr/bin/bash
export PREFIX=/data/data/com.termux/files/usr
export PATH=$PREFIX/bin:$PATH
export HOME=/data/data/com.termux/files/home
export TMPDIR=$PREFIX/tmp
export LD_LIBRARY_PATH=$PREFIX/lib

LOG="$HOME/AntiVavilon/logs/radio_play.log"
MAIN_FILE="$HOME/AntiVavilon/content/radio/03_radio_client_ru.mp3"
BACKUP_FILE="$HOME/AntiVavilon/content/radio/backup_hour.mp3"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] === Start playback ===" >> "$LOG"
sleep 2

PLAY=""
if [ -f "$MAIN_FILE" ]; then
    AGE=$(( $(date +%s) - $(stat -c %Y "$MAIN_FILE") ))
    if [ "$AGE" -lt 900 ]; then
        PLAY="$MAIN_FILE"
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Using MAIN (age ${AGE}s)" >> "$LOG"
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] MAIN stale (${AGE}s), fallback to backup" >> "$LOG"
    fi
fi

if [ -z "$PLAY" ] && [ -f "$BACKUP_FILE" ]; then
    PLAY="$BACKUP_FILE"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Using BACKUP" >> "$LOG"
fi

if [ -z "$PLAY" ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ALERT: no valid file!" >> "$LOG"
    exit 1
fi

termux-media-player play "$PLAY" >> "$LOG" 2>&1
sleep 15

# Live-check через termux-media-player info
INFO=$(termux-media-player info 2>&1)
if echo "$INFO" | grep -q "Status: Playing"; then
    POS=$(echo "$INFO" | grep "Current Position" | head -1 | sed 's/.*: //')
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] OK: playing ($POS)" >> "$LOG"
else
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ALERT: not playing, retry" >> "$LOG"
    termux-media-player play "$PLAY" >> "$LOG" 2>&1
    sleep 5
    INFO2=$(termux-media-player info 2>&1)
    if echo "$INFO2" | grep -q "Status: Playing"; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] OK after retry" >> "$LOG"
    else
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] FAIL: still not playing" >> "$LOG"
    fi
fi

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Done" >> "$LOG"
