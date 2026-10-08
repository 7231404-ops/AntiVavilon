#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
BACKUP_DIR="$BASE_DIR/backups/cold_vault"
LOGS_DIR="$BASE_DIR/logs"
STAMP=$(date "+%Y%m%d_%H%M%S")
TARGET_DIR="$BACKUP_DIR/snap_$STAMP"
ARCHIVE="$BACKUP_DIR/cold_vault_${STAMP}_nightly.tar.gz"

mkdir -p "$TARGET_DIR" "$TARGET_DIR/data" "$TARGET_DIR/core" \
         "$TARGET_DIR/commercial" "$TARGET_DIR/db" "$TARGET_DIR/cache" \
         "$LOGS_DIR"

for db in \
    "core/state.db" \
    "tch20_v2/data/tch20_ledger.db" \
    "antivavilon.db" \
    "antivavilon_node.db" \
    "commercial/mustang_depot.db" \
    "radio.db" \
    "tubeteika_admin.db" \
    "clients.db" \
    "finance.db" \
    "billing.db" \
    "leads.db" \
    "content.db" \
    "data/mustang_depot.db" \
    "data/a18.db" \
    "data/a18_foundation.db" \
    "data/antivavilon.db" \
    "data/billing.db" \
    "data/app.db" \
    "data/kontur_leads.db" \
    "db/subscribers.db" \
; do
    src="$BASE_DIR/$db"
    [ -f "$src" ] || continue
    dst="$TARGET_DIR/$db"
    mkdir -p "$(dirname "$dst")"
    sqlite3 "$src" ".backup '$dst'" 2>/dev/null \
        || cp "$src" "$dst" 2>/dev/null \
        || echo "[!] пропущено: $db" >> "$LOGS_DIR/backup_warnings.log"
done

cp -r "$BASE_DIR/docs" "$TARGET_DIR/" 2>/dev/null || true
cp -r "$BASE_DIR/scripts" "$TARGET_DIR/" 2>/dev/null || true
mkdir -p "$TARGET_DIR/gateway"
[ -f "$BASE_DIR/commercial/gateway/bot_showcase.py" ] && \
    cp "$BASE_DIR/commercial/gateway/bot_showcase.py" "$TARGET_DIR/gateway/"
[ -f "$BASE_DIR/tubeteika_cron_scheduler.py" ] && \
    cp "$BASE_DIR/tubeteika_cron_scheduler.py" "$TARGET_DIR/"
[ -f "$BASE_DIR/RELEASE_MANIFEST_v1.1.4.md" ] && \
    cp "$BASE_DIR/RELEASE_MANIFEST_v1.1.4.md" "$TARGET_DIR/"
[ -f "$BASE_DIR/control/backup_cold_vault.sh" ] && \
    cp "$BASE_DIR/control/backup_cold_vault.sh" "$TARGET_DIR/control_backup_cold_vault.sh"

tar -czf "$ARCHIVE" -C "$TARGET_DIR" .
rm -rf "$TARGET_DIR"

if ! tar -tzf "$ARCHIVE" >/dev/null 2>&1; then
    echo "[-] [CRITICAL] Архив $ARCHIVE поврежден!" >&2
    rm -f "$ARCHIVE"
    exit 1
fi

(cd "$BACKUP_DIR" && sha256sum "$(basename "$ARCHIVE")" > "$(basename "$ARCHIVE").sha256")

find "$BACKUP_DIR" -type f -name "cold_vault_*.tar.gz" -mtime +14 -delete
find "$BACKUP_DIR" -type f -name "cold_vault_*.tar.gz.sha256" -mtime +14 -delete

[ -d "$LOGS_DIR/runit" ] && find "$LOGS_DIR/runit" -type f -mtime +7 -delete
find "$LOGS_DIR" -maxdepth 1 -type f -name "*.log" -mtime +30 -delete

HB_LOG="$LOGS_DIR/cron_heartbeat.log"
if [ -f "$HB_LOG" ] && [ "$(wc -l < "$HB_LOG")" -gt 1200 ]; then
    tail -n 1000 "$HB_LOG" > "$HB_LOG.tmp" && mv "$HB_LOG.tmp" "$HB_LOG"
fi

echo "[+] Ночной сейф запечатан: $(basename "$ARCHIVE") ($(du -h "$ARCHIVE" | cut -f1))"
