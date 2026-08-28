#!/bin/sh

BASE_DIR="$HOME/AntiVavilon"
LOG_DIR="$BASE_DIR"

echo "=================================================="
echo "      A18 MEDIA HOLDING — PRODUCTION AUDIT        "
echo "=================================================="
echo ""

check_daemon() {
    MOD_NAME="$1"; PROC_PATTERN="$2"; FILE_PATH="$3"; LOG_FILE="$4"; OUT_PATH="$5"
    PID=$(ps aux | grep -E "$PROC_PATTERN" | grep -v grep | awk '{print $2}' | head -n 1)
    [ -f "$FILE_PATH" ] && EX_FILE="OK" || EX_FILE="MISSING"
    [ -n "$PID" ] && STATUS_PROC="RUNNING (PID $PID)" || STATUS_PROC="STOPPED"
    [ -e "$OUT_PATH" ] && STATUS_OUT="HAS_DATA" || STATUS_OUT="EMPTY"
    [ -f "$LOG_FILE" ] && LAST_LOG=$(tail -n 1 "$LOG_FILE" 2>/dev/null | cut -c 1-45) || LAST_LOG="NO_LOG"
    
    [ "$EX_FILE" = "OK" ] && [ -n "$PID" ] && VERDICT="PASS" || VERDICT="FAIL"
    printf "%-18s | %-15s | %-8s | %-10s | %-6s\n" "$MOD_NAME" "$STATUS_PROC" "$EX_FILE" "$STATUS_OUT" "$VERDICT"
    echo "  └─ Evidence: Log: $LAST_LOG"
    echo "--------------------------------------------------------------------------------"
}

check_task() {
    MOD_NAME="$1"; FILE_PATH="$2"; LOG_FILE="$3"; OUT_DIR="$4"
    [ -f "$FILE_PATH" ] && EX_FILE="OK" || EX_FILE="MISSING"
    [ -d "$OUT_DIR" ] && [ "$(ls -A $OUT_DIR 2>/dev/null)" ] && STATUS_OUT="HAS_DATA" || STATUS_OUT="EMPTY"
    [ -f "$LOG_FILE" ] && LAST_LOG=$(tail -n 1 "$LOG_FILE" 2>/dev/null | cut -c 1-45) || LAST_LOG="NO_LOG"
    
    [ "$EX_FILE" = "OK" ] && [ "$STATUS_OUT" = "HAS_DATA" ] && VERDICT="PASS" || VERDICT="FAIL"
    printf "%-18s | %-15s | %-8s | %-10s | %-6s\n" "$MOD_NAME" "CRON/ON-DEMAND" "$EX_FILE" "$STATUS_OUT" "$VERDICT"
    echo "  └─ Evidence: Log: $LAST_LOG"
    echo "--------------------------------------------------------------------------------"
}

echo "MODULE             | PROCESS         | FILE     | OUTPUT     | VERDICT"
echo "================================================================================"

check_daemon "RADIO ENGINE" "a18_radio_engine" "$BASE_DIR/a18_radio_engine.py" "$LOG_DIR/radio_engine.log" "$BASE_DIR/media/radio/tracks"
check_daemon "BOT FARM" "bot_farm_engine" "$BASE_DIR/bot_farm_engine.py" "$LOG_DIR/bot_farm.log" "$BASE_DIR/tokens.txt"
check_task   "AI NEWS / DJ" "$BASE_DIR/ai_dj.py" "$LOG_DIR/ai_dj.log" "$BASE_DIR/media/radio/intros"
check_task   "CONTENT FACTORY" "$BASE_DIR/ai_content_factory.py" "$LOG_DIR/factory.log" "$BASE_DIR/media/radio/comedy"
check_task   "SHORTS FACTORY" "$BASE_DIR/shorts_generator.py" "$LOG_DIR/shorts.log" "$BASE_DIR/media/video/ready_shorts"

echo ""
echo "SYSTEM & INFRASTRUCTURE AUDIT:"
echo "--------------------------------------------------------------------------------"
CRON_PID=$(ps aux | grep -E "crond" | grep -v grep | awk '{print $2}')
[ -n "$CRON_PID" ] && echo "[✓] CROND SERVICE    : RUNNING (PID $CRON_PID)" || echo "[✗] CROND SERVICE    : NOT RUNNING"
[ -f "$BASE_DIR/watchdog.sh" ] && echo "[✓] WATCHDOG SCRIPT  : PRESENT" || echo "[✗] WATCHDOG SCRIPT  : MISSING"
[ -f "$BASE_DIR/cleaner.sh" ] && echo "[✓] CLEANER SCRIPT   : PRESENT" || echo "[✗] CLEANER SCRIPT   : MISSING"
[ -d "$BASE_DIR/quarantine" ] && echo "[✓] QUARANTINE DIR   : PRESENT" || echo "[✗] QUARANTINE DIR   : MISSING"
echo "=================================================="
