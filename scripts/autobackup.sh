#!/data/data/com.termux/files/usr/bin/sh
BACKUP_DIR="/data/data/com.termux/files/home/AntiVavilon/backups"
DEST_SDCARD="/sdcard/Download"
mkdir -p "$BACKUP_DIR"
TIMESTAMP=$(date +%Y%m%d_%H%M)
BACKUP_FILE="${BACKUP_DIR}/antivavilon_${TIMESTAMP}.db"

# Горячий снимок базы SQLite
sqlite3 /data/data/com.termux/files/home/AntiVavilon/antivavilon.db ".backup '${BACKUP_FILE}'"
cp "${BACKUP_FILE}" "${DEST_SDCARD}/" 2>/dev/null || true

# Оставляем последние 7 снимков
ls -t ${BACKUP_DIR}/antivavilon_*.db 2>/dev/null | tail -n +8 | xargs rm -f 2>/dev/null || true
