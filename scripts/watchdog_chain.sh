#!/bin/bash
set -uo pipefail

ALERT_SCRIPT="$HOME/AntiVavilon/scripts/send_alert.sh"
VERIFY_SCRIPT="$HOME/AntiVavilon/scripts/verify_chain.py"

OUTPUT=$(python3 "$VERIFY_SCRIPT" 2>&1)
EXIT_CODE=$?

if [ $EXIT_CODE -ne 0 ]; then
    "$ALERT_SCRIPT" "CRITICAL" "АВАРИЯ ХЕШ-ЦЕПИ" "$OUTPUT"
fi
