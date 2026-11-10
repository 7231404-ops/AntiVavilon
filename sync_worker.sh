#!/data/data/com.termux/files/usr/bin/bash
DB="$HOME/AntiVavilon/ofd_queue.db"

while true; do
    if ping -c 1 -W 1 8.8.8.8 > /dev/null 2>&1; then
        QUEUED=$(sqlite3 "$DB" "SELECT count(*) FROM receipts WHERE status='QUEUED';" 2>/dev/null || echo 0)
        if [ "$QUEUED" -gt 0 ]; then
            sqlite3 "$DB" "UPDATE receipts SET status='SYNCED' WHERE status='QUEUED';"
            echo "[$(date '+%d.%m %H:%M:%S')] Сброшено чеков из буфера: $QUEUED" >> ~/AntiVavilon/sync.log
        fi
    fi
    sleep 3
done
