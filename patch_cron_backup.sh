#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
BKP_SCRIPT="$BASE_DIR/control/backup_cold_vault.sh"

echo "=== [1/3] Обновление регламента ночного бэкапа (03:15) ==="
cat << 'SEOF' > "$BKP_SCRIPT"
#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
BACKUP_DIR="$BASE_DIR/backups/cold_vault"
LOGS_DIR="$BASE_DIR/logs"
STAMP=$(date "+%Y%m%d_%H%M%S")
TARGET_DIR="$BACKUP_DIR/snap_$STAMP"
ARCHIVE="$BACKUP_DIR/cold_vault_${STAMP}_nightly.tar.gz"

mkdir -p "$TARGET_DIR" "$LOGS_DIR"

# 1. Горячие снимки SQLite через безопасный .backup API
[ -f "$BASE_DIR/core/state.db" ] && sqlite3 "$BASE_DIR/core/state.db" ".backup '$TARGET_DIR/state.db'" 2>/dev/null || true
sqlite3 "$BASE_DIR/tch20_v2/data/tch20_ledger.db" ".backup '$TARGET_DIR/tch20_ledger.db'"

# 2. Копирование сопутствующих артефактов в снимок
cp -r "$BASE_DIR/docs" "$TARGET_DIR/"
cp -r "$BASE_DIR/scripts" "$TARGET_DIR/"
mkdir -p "$TARGET_DIR/gateway"
[ -f "$BASE_DIR/commercial/gateway/bot_showcase.py" ] && cp "$BASE_DIR/commercial/gateway/bot_showcase.py" "$TARGET_DIR/gateway/"
[ -f "$BASE_DIR/tubeteika_cron_scheduler.py" ] && cp "$BASE_DIR/tubeteika_cron_scheduler.py" "$TARGET_DIR/"
[ -f "$BASE_DIR/RELEASE_MANIFEST_v1.1.4.md" ] && cp "$BASE_DIR/RELEASE_MANIFEST_v1.1.4.md" "$TARGET_DIR/"

# 3. Упаковка и валидация
tar -czf "$ARCHIVE" -C "$TARGET_DIR" .
rm -rf "$TARGET_DIR"

if ! tar -tzf "$ARCHIVE" >/dev/null 2>&1; then
    echo "[-] [CRITICAL] Архив $ARCHIVE поврежден при создании!" >&2
    rm -f "$ARCHIVE"
    exit 1
fi

# 4. Фиксация sidecar SHA-256 (относительное имя файла для sha256sum -c)
(cd "$BACKUP_DIR" && sha256sum "$(basename "$ARCHIVE")" > "$(basename "$ARCHIVE").sha256")

# 5. Ротация архивов (старше 14 дней)
find "$BACKUP_DIR" -type f -name "cold_vault_*.tar.gz" -mtime +14 -delete
find "$BACKUP_DIR" -type f -name "cold_vault_*.tar.gz.sha256" -mtime +14 -delete

# 6. Санитария логов
[ -d "$LOGS_DIR/runit" ] && find "$LOGS_DIR/runit" -type f -mtime +7 -delete
find "$LOGS_DIR" -maxdepth 1 -type f -name "*.log" -mtime +30 -delete

# 7. Ротация heartbeat
HB_LOG="$LOGS_DIR/cron_heartbeat.log"
if [ -f "$HB_LOG" ] && [ "$(wc -l < "$HB_LOG")" -gt 1200 ]; then
    tail -n 1000 "$HB_LOG" > "$HB_LOG.tmp" && mv "$HB_LOG.tmp" "$HB_LOG"
fi

echo "[+] Ночной сейф запечатан: $(basename "$ARCHIVE")"
SEOF
chmod +x "$BKP_SCRIPT"
echo "Скрипт $BKP_SCRIPT успешно обновлен под полный стандарт."

echo "=== [2/3] Изоляция устаревших архивов treasury ==="
mkdir -p "$BASE_DIR/backups/archive_legacy"
mv "$BASE_DIR/backups/treasury"/* "$BASE_DIR/backups/archive_legacy/" 2>/dev/null || true
rmdir "$BASE_DIR/backups/treasury" 2>/dev/null || true
echo "Наследие перемещено в backups/archive_legacy/."

echo "=== [3/3] Очистка неполного слепка 15:46 ==="
rm -f "$BASE_DIR/backups/cold_vault/cold_vault_20261007_154613.tar.gz"
echo "Каталог cold_vault очищен от сиротских файлов."
