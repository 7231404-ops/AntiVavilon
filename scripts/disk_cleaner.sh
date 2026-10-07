#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$HOME/AntiVavilon"
LOG_FILE="$BASE_DIR/storage/disk_cleaner.log"
mkdir -p "$BASE_DIR/storage"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "🧹 [СТАРТ] Запуск плановой очистки среды Citadel A18..."

# 1. Удаление промежуточных видео/аудио артефактов старше 24 часов
find "$BASE_DIR/data" "$BASE_DIR/storage" "$BASE_DIR" -maxdepth 2 \
    \( -name "*.raw" -o -name "temp_*.mp4" -o -name "temp_*.wav" \) \
    -type f -mtime +1 -delete 2>/dev/null || true

# Удаление старых сгенерированных шортсов старше 2 суток
find "$BASE_DIR" "$BASE_DIR/data" -maxdepth 2 \
    \( -name "shorts_*.mp4" -o -name "Lissajous_*.mp4" \) \
    -type f -mtime +2 -delete 2>/dev/null || true

log "✅ Временные медиа-артефакты очищены."

# 2. Ротация тяжелых логов (> 15 MB): сохраняем последние 2000 строк
find "$BASE_DIR" -name "*.log" -type f -size +15M 2>/dev/null | while read -r f; do
    log "⚠️ Лог $f превысил 15MB. Усечение..."
    tail -n 2000 "$f" > "${f}.tmp" && mv "${f}.tmp" "$f"
done
log "✅ Проверка объема логов завершена."

# 3. Очистка временных кэшей Termux/Python
rm -rf "$HOME/.cache/pip" 2>/dev/null || true
rm -rf "$BASE_DIR"/**/__pycache__ 2>/dev/null || true
apt clean 2>/dev/null || true

FREE_GB=$(df -h "$HOME" | awk 'NR==2 {print $4}'
log "🏁 [ФИНИШ] Очистка выполнена. Свободно на диске: ${FREE_GB}."
