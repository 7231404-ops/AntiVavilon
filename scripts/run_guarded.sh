#!/usr/bin/env bash
set -uo pipefail

BASE_DIR="$HOME/AntiVavilon"
TASK_NAME="$1"
shift
CMD=("$@")

mkdir -p "$BASE_DIR/logs/tmp"
LOG_TMP="$BASE_DIR/logs/tmp/cron_fail_${TASK_NAME}_$$.log"

send_error_tg() {
    local err_tail="$1"
    python3 - << PY
import sys, urllib.request, json
from pathlib import Path
base = Path("$BASE_DIR")
sys.path.insert(0, str(base))
try:
    import remote_bot
    token = getattr(remote_bot, "TOKEN", None) or getattr(remote_bot, "BOT_TOKEN", None)
    chat_id = getattr(remote_bot, "ADMIN_CHAT_ID", None) or getattr(remote_bot, "CHAT_ID", None)
    if not chat_id:
        p = base / "data" / "last_chat_id.txt"
        if p.exists(): chat_id = p.read_text().strip()
    if token and chat_id:
        msg = f"❌ *ОШИБКА РЕГЛАМЕНТНОЙ ЗАДАЧИ: $TASK_NAME*\n\n\`\`\`\n{'''$err_tail'''}\n\`\`\`"
        payload = {"chat_id": chat_id, "text": msg, "parse_mode": "Markdown"}
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"}
        )
        urllib.request.urlopen(req, timeout=10)
except Exception:
    pass
PY
}

if ! "${CMD[@]}" > "$LOG_TMP" 2>&1; then
    exit_code=$?
    err_snippet=$(tail -n 12 "$LOG_TMP" 2>/dev/null || echo "Empty log")
    send_error_tg "$err_snippet"
    rm -f "$LOG_TMP"
    exit $exit_code
fi

rm -f "$LOG_TMP"
