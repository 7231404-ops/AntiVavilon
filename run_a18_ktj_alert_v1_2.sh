#!/data/data/com.termux/files/usr/bin/bash

set -u

ROOT="$HOME/AntiVavilon"

cd "$ROOT" || exit 1

LOG_DIR="$ROOT/logs"
mkdir -p "$LOG_DIR"

LOG_FILE="$LOG_DIR/a18_ktj_alert_v1_2.log"

{
    echo
    echo "============================================================"
    echo "A18 KTJ ALERT V1.2 RUN"
    echo "TIME: $(date '+%Y-%m-%d %H:%M:%S %Z')"
    echo "============================================================"

    echo
    echo "--- EXECUTING V1.1 ENGINE ---"

    python3 "$ROOT/a18_ktj_telegram_alert_v1_1.py"

    RC=$?

    echo
    echo "EXIT CODE: $RC"

    if [ "$RC" -eq 0 ]; then
        echo "RUN STATUS: OK"
    else
        echo "RUN STATUS: ERROR"
    fi

    echo "============================================================"

    exit "$RC"

} >> "$LOG_FILE" 2>&1
