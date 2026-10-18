#!/data/data/com.termux/files/usr/bin/bash
# АНТИВАВИЛОН // ДИСПЕТЧЕР СВОДОК (3 РАЗА В ДЕНЬ)
cd "$HOME/AntiVavilon" || exit 1

LAST_SLOT=""

while true; do
    HOUR=$(date +%H)
    MINUTE=$(date +%M)

    # Слоты отправки: 08:00, 14:00, 20:00 (окно первых 5 минут часа)
    CURRENT_SLOT=""
    if [ "$HOUR" -eq 8 ] && [ "$MINUTE" -lt 5 ]; then
        CURRENT_SLOT="08:00"
    elif [ "$HOUR" -eq 14 ] && [ "$MINUTE" -lt 5 ]; then
        CURRENT_SLOT="14:00"
    elif [ "$HOUR" -eq 20 ] && [ "$MINUTE" -lt 5 ]; then
        CURRENT_SLOT="20:00"
    fi

    if [ -n "$CURRENT_SLOT" ] && [ "$LAST_SLOT" != "$CURRENT_SLOT" ]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Отправка регулярного отчета за слот $CURRENT_SLOT..." >> logs/health_cron.log
        python3 scripts/telegram_health_report.py >> logs/health_cron.log 2>&1
        LAST_SLOT="$CURRENT_SLOT"
    fi

    # Проверка каждые 60 секунд
    sleep 60
done
