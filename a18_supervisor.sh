#!/data/data/com.termux/files/usr/bin/bash
BASE_DIR="$HOME/AntiVavilon"
LOG_DIR="$BASE_DIR/logs"
mkdir -p "$LOG_DIR"

termux-wake-lock 2>/dev/null

echo "[$(date)] A18 Supervisor запущен (второй уровень защиты)" >> "$LOG_DIR/supervisor.log"

while true; do
    # Проверяем, жив ли основной демон
    if ! pgrep -f "a18_core_daemon.py" > /dev/null 2>&1; then
        echo "[$(date)] ВНИМАНИЕ: a18_core_daemon.py упал. Перезапуск..." >> "$LOG_DIR/supervisor.log"
        nohup python3 "$BASE_DIR/a18_core_daemon.py" >> "$LOG_DIR/daemon.log" 2>&1 &
        sleep 3
    fi

    # Раз в час чистим слишком раздувшиеся логи
    HOUR=$(date +%H%M)
    if [ "$HOUR" = "0300" ] || [ "$HOUR" = "1500" ]; then
        python3 "$BASE_DIR/a18_disk_guard.py" >> "$LOG_DIR/disk_guard.log" 2>&1
    fi

    sleep 120
done
