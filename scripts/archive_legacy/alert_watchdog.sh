#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
LOG_DIR="$BASE_DIR/logs"
ARCHIVE_DIR="$LOG_DIR/archive"
MAX_SIZE_BYTES=$((5 * 1024 * 1024)) # 5 MB

send_tg_alert() {
    local text="$1"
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
        payload = {"chat_id": chat_id, "text": """$text""", "parse_mode": "Markdown"}
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{token}/sendMessage",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"}
        )
        urllib.request.urlopen(req, timeout=10)
except Exception as e:
    pass
PY
}

# 1. Проверка жизнеспособности crond
if ! pgrep -f crond >/dev/null 2>&1; then
    # Попытка реанимации через termux-services или прямой запуск
    if command -v sv >/dev/null 2>&1 && [ -d "$PREFIX/var/service/crond" ]; then
        sv up crond || true
    else
        crond || true
    fi
    sleep 1
    if pgrep -f crond >/dev/null 2>&1; then
        send_tg_alert "⚠️ *ВНИМАНИЕ: Сбой crond*\nДемон планировщика был остановлен, но успешно реанимирован сторожем."
    else
        send_tg_alert "🚨 *КРИТИЧЕСКИЙ СБОЙ: crond*\nПланировщик упал и не смог перезапуститься! Требуется ручное вмешательство."
    fi
fi

# 2. Ротация логов тяжелее 5 МБ
mkdir -p "$ARCHIVE_DIR"
for logfile in "$LOG_DIR"/*.log; do
    [ -f "$logfile" ] || continue
    fsize=$(wc -c < "$logfile" 2>/dev/null || echo 0)
    if [ "$fsize" -gt "$MAX_SIZE_BYTES" ]; then
        ts=$(date +%Y%m%d_%H%M%S)
        bname=$(basename "$logfile" .log)
        tar_name="$ARCHIVE_DIR/${bname}_${ts}.log.gz"
        gzip -c "$logfile" > "$tar_name"
        : > "$logfile"
        echo "[$(date)] Rotated $logfile -> $tar_name" >> "$LOG_DIR/watchdog.log"
    fi
done

# Чистим архивы старше 14 дней
find "$ARCHIVE_DIR" -name "*.log.gz" -type f -mtime +14 -delete 2>/dev/null || true
