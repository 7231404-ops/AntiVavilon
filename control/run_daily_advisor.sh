#!/data/data/com.termux/files/usr/bin/bash
BASE_DIR="$HOME/AntiVavilon"
LOG="$BASE_DIR/logs/advisor_daily.log"
mkdir -p "$BASE_DIR/logs"

echo "[$(date)] Daily Advisor tick" >> "$LOG"

# Обычный запуск (сработает Daily Gate)
python3 "$BASE_DIR/control/advisor.py" >> "$LOG" 2>&1

# Проверяем, появился ли сегодняшний дайджест в published_events
TODAY=$(date +%Y-%m-%d)
DIGEST_KEY=$(python3 -c "import hashlib,datetime; print(hashlib.sha256(f'advisor_digest_{datetime.date.today().isoformat()}'.encode()).hexdigest())")

FOUND=$(sqlite3 "$BASE_DIR/core/state.db" "SELECT COUNT(*) FROM published_events WHERE event_hash='$DIGEST_KEY';" 2>/dev/null || echo 0)

if [ "$FOUND" = "0" ]; then
    echo "[$(date)] ALERT: Daily digest for $TODAY NOT published" >> "$LOG"
    # Можно позже добавить вызов send_message, пока просто пишем в лог
else
    echo "[$(date)] Daily digest for $TODAY confirmed" >> "$LOG"
fi
