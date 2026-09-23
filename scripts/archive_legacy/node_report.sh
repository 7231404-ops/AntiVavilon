#!/bin/bash
set -euo pipefail

ALERT_SCRIPT="$HOME/AntiVavilon/scripts/send_alert.sh"
DASH_SCRIPT="$HOME/AntiVavilon/scripts/dashboard.sh"

REPORT_BODY=$("$DASH_SCRIPT" 2>&1)
"$ALERT_SCRIPT" "INFO" "Регулярный статус узла" "$REPORT_BODY"
