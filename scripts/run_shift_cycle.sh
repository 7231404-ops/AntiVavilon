#!/data/data/com.termux/files/usr/bin/bash
set -e
SHIFT="$1"
[ -z "$SHIFT" ] && SHIFT="CYCLE"

HOME_DIR=/data/data/com.termux/files/home/AntiVavilon
LOG=$HOME_DIR/logs/cron_shifts.log
SCHEMA_LOG=$HOME_DIR/logs/schema_alerts.log

cd "$HOME_DIR"

# --- Schema drift check (диагностика, не блокирует смену) ---
for g in mustang_guard schema_guard; do
    out=$(python3 "modules/${g}.py" 2>&1 || true)
    if echo "$out" | grep -q 'СТАТУС:[[:space:]]*PASS'; then
        echo "[$(date -u +%FT%TZ)] OK  $g PASS" >> "$SCHEMA_LOG"
    else
        echo "[$(date -u +%FT%TZ)] FAIL $g — drift detected" >> "$SCHEMA_LOG"
        echo "$out" >> "$SCHEMA_LOG"
        echo "-----" >> "$SCHEMA_LOG"
    fi
done

# --- Основной цикл смены ---
python3 modules/daily_dispatcher.py "$SHIFT" >> "$LOG" 2>&1
python3 scripts/push_shift_report.py "$SHIFT" >> "$LOG" 2>&1
