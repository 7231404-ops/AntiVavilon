#!/data/data/com.termux/files/usr/bin/bash
set -e

REPO_DIR="$HOME/AntiVavilon"
LOG_FILE="$REPO_DIR/logs/nightly_maintenance.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

mkdir -p "$REPO_DIR/logs"
echo "[$TIMESTAMP] === Запуск ночного регламента ===" >> "$LOG_FILE"

cd "$REPO_DIR"

# 1. Запуск E2E-теста
echo "[$TIMESTAMP] Запуск E2E-теста кассы и доставки..." >> "$LOG_FILE"
if python a18_test_e2e_cashier_delivery.py >> "$LOG_FILE" 2>&1; then
    echo "[$TIMESTAMP] [OK] E2E-тест успешно пройден." >> "$LOG_FILE"
else
    echo "[$TIMESTAMP] [FAIL] E2E-тест завершился с ошибкой! Проверьте логи." >> "$LOG_FILE"
    exit 1
fi

# 2. Ночное резервное копирование БД (если тест прошел)
echo "[$TIMESTAMP] Запуск резервного копирования БД..." >> "$LOG_FILE"
# Добавьте сюда вашу команду дампа (например, sqlite3 backup или cp db):
# cp "$REPO_DIR/a18_docflow.db" "$REPO_DIR/backups/a18_docflow_$(date +%Y%m%d).db"
echo "[$TIMESTAMP] [OK] Регламент завершен успешно." >> "$LOG_FILE"
