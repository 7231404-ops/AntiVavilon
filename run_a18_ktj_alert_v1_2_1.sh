#!/data/data/com.termux/files/usr/bin/bash

set -u

ROOT="$HOME/AntiVavilon"

cd "$ROOT" || exit 1

LOG_DIR="$ROOT/logs"
LOCK_DIR="$ROOT/runtime/a18_ktj_alert_v1_2_1.lock"

mkdir -p "$LOG_DIR"
mkdir -p "$ROOT/runtime"

LOG_FILE="$LOG_DIR/a18_ktj_alert_v1_2_1.log"

# ============================================================
# LOCK PROTECTION
# ============================================================

if ! mkdir "$LOCK_DIR" 2>/dev/null; then

    {
        echo
        echo "============================================================"
        echo "A18 KTJ ALERT V1.3"
        echo "TIME: $(date '+%Y-%m-%d %H:%M:%S %Z')"
        echo "============================================================"
        echo "RUN STATUS: SKIPPED_LOCKED"
        echo "REASON: ANOTHER INSTANCE IS ALREADY RUNNING"
        echo "============================================================"
    } >> "$LOG_FILE"

    exit 0
fi

cleanup() {
    rmdir "$LOCK_DIR" 2>/dev/null || true
}

trap cleanup EXIT INT TERM

# ============================================================
# EXECUTION
# ============================================================

{
    echo
    echo "============================================================"
    echo "A18 KTJ ALERT V1.3 HARDENED RUN"
    echo "TIME: $(date '+%Y-%m-%d %H:%M:%S %Z')"
    echo "============================================================"

    echo
    echo "--- LOCK STATUS ---"
    echo "LOCK: ACQUIRED"

    echo
    echo "--- EXECUTING V1.3 ENGINE ---"

    python3 "$ROOT/a18_ktj_telegram_alert_v1_3.py"

    RC=$?

    echo
    echo "EXIT CODE: $RC"

    if [ "$RC" -eq 0 ]; then
        echo "RUN STATUS: OK"
    else
        echo "RUN STATUS: ERROR"
    fi

    echo
    echo "--- LOCK RELEASE ---"
    echo "LOCK: RELEASED"

    echo "============================================================"

    exit "$RC"

} >> "$LOG_FILE" 2>&1
