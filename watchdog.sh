#!/data/data/com.termux/files/usr/bin/bash
# ==============================================================================
# ПОЛНЫЙ АВТОПИЛОТ: Суверенный Сторож + Авто-Оплата + Отчеты 3 раза в день
# Тайминги отчетов: 08:00 | 12:00 | 18:00
# ==============================================================================

WORK_DIR="$HOME/AntiVavilon"
LOG_FILE="$WORK_DIR/watchdog.log"
REPORT_ARCHIVE="$WORK_DIR/reports_daily.log"

cd "$WORK_DIR" || exit 1

LAST_REPORT_HOUR=""

log_msg() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

log_msg "[*] Автопилот запущен. Контроль счетов и отчетов 3 раза в день активен."

while true; do
    CURRENT_HOUR=$(date '+%H')
    CURRENT_MIN=$(date '+%M')

    # 1. Авто-проверка входящих оплат (каждую минуту)
# python3 auto_pay_watcher.py >> "$LOG_FILE" 2>&1

    # 2. Формирование отчетов 3 раза в день (08:00, 12:00, 18:00)
    if [ "$CURRENT_MIN" == "00" ] && [ "$CURRENT_HOUR" != "$LAST_REPORT_HOUR" ]; then
        if [ "$CURRENT_HOUR" == "08" ] || [ "$CURRENT_HOUR" == "12" ] || [ "$CURRENT_HOUR" == "18" ]; then
            log_msg "[!] Генерация обязательного контрольного среза ($CURRENT_HOUR:00)..."
            echo -e "\n=== ОТЧЕТ НА $CURRENT_HOUR:00 ===" >> "$REPORT_ARCHIVE"
            ./report_node.sh >> "$REPORT_ARCHIVE"
            LAST_REPORT_HOUR="$CURRENT_HOUR"
            log_msg "[+] Срез $CURRENT_HOUR:00 зафиксирован в $REPORT_ARCHIVE"
        fi
    fi

    # 3. Плановая проверка баз данных раз в 4 часа
    if [ $(( (10#$CURRENT_HOUR) % 4 )) -eq 0 ] && [ "$CURRENT_MIN" == "00" ]; then
        for db in "a18_docflow.db" "slavic_sovereign.db" "antivavilon_node.db"; do
            if [ -f "$db" ]; then
                INTEGRITY=$(sqlite3 "$db" "PRAGMA integrity_check;")
                if [ "$INTEGRITY" != "ok" ]; then
                    log_msg "[ALERT] База $db повреждена: $INTEGRITY"
                fi
            fi
        done
    fi

    # Засыпаем на 60 секунд
    sleep 60
done
