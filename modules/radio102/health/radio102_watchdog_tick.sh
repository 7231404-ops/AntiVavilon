#!/data/data/com.termux/files/usr/bin/bash
# Проверка здоровья радиомодуля для интеграции в основной watchdog
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if ! "$SCRIPT_DIR/radio102_health.sh" >/dev/null 2>&1; then
    # Если healthcheck зафейлился, перезапускаем runit сервисы
    sv restart a18-radio102-icecast >/dev/null 2>&1 || true
    sv restart a18-radio102-relay >/dev/null 2>&1 || true
fi
