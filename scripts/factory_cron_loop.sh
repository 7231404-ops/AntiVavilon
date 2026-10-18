#!/data/data/com.termux/files/usr/bin/bash
# АНТИВАВИЛОН // АВТОНОМНЫЙ ЦИКЛ ПРОИЗВОДСТВА
cd "$HOME/AntiVavilon" || exit 1

# Интервал между артефактами (в секундах): 14400 = 4 часа
INTERVAL=14400

while true; do
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Запуск фабричного цикла..." >> logs/factory_daemon.log
    python3 scripts/factory_pipeline.py >> logs/factory_daemon.log 2>&1
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] Цикл завершен. Сон на $INTERVAL сек." >> logs/factory_daemon.log
    sleep "$INTERVAL"
done
