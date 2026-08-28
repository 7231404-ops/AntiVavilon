#!/data/data/com.termux/files/usr/bin/bash

set -euo pipefail

PROJECT="$HOME/AntiVavilon"
PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"

SERVICE="$PREFIX/var/service/a18-surzhik-bot"

REPORT_DIR="$PROJECT/reports"

mkdir -p "$REPORT_DIR"

REPORT="$REPORT_DIR/surzhik_cleanup_$(date +%Y%m%d_%H%M%S).txt"


echo "A18 SURZHIK CLEANUP v1.1"
echo "========================="
echo "Дата: $(date)"
echo


{


echo "=== SERVICE STATUS BEFORE ==="

sv status "$SERVICE" 2>&1 || true

echo


echo "=== RUNNING PROCESSES ==="

pgrep -af \
"a18_surzhik_bot.py|a18_sales_bot.py" \
|| true


echo


echo "=== SEARCH OLD SALES PROCESS ==="


OLD_PID=$(

pgrep -f \
"python3.*a18_sales_bot.py" \
| head -n 1 \
|| true

)


if [ -n "${OLD_PID}" ]; then


    echo "Найден старый Sales PID: $OLD_PID"


    CMD=$(

    tr '\0' ' ' \
    < "/proc/$OLD_PID/cmdline" \
    2>/dev/null \
    || true

    )


    echo "CMD: $CMD"


    case "$CMD" in

        *a18_sales_bot.py*)

            echo "Подтвержден Sales процесс"

            ;;


        *)

            echo "ОШИБКА: неизвестный процесс"
            exit 1

            ;;

    esac


    echo "Остановка PID $OLD_PID"

    kill -TERM "$OLD_PID" || true


    sleep 5


    if [ -d "/proc/$OLD_PID" ]; then

        echo "SIGTERM не помог. SIGKILL"

        kill -KILL "$OLD_PID" || true

    fi


else


    echo "Старый Sales процесс не найден"


fi



echo


echo "=== START SURZHIK LOG ==="


if [ -d "$SERVICE/log" ]; then


    sv up "$SERVICE/log" || true

    sleep 2


    sv status "$SERVICE/log" || true


else

    echo "log service отсутствует"

fi



echo


echo "=== CHECK SURZHIK ==="


NEW_PID=$(

pgrep -f \
"python3.*a18_surzhik_bot.py" \
| head -n 1 \
|| true

)


if [ -z "$NEW_PID" ]; then


    echo "ERROR: Surzhik не найден"

    exit 1


fi


echo "Surzhik PID: $NEW_PID"



echo


echo "=== FINAL PROCESS LIST ==="


pgrep -af \
"a18_surzhik_bot.py|a18_sales_bot.py" \
|| true



echo


echo "=== LOG ==="


LOG="$PREFIX/var/log/sv/a18-surzhik-bot/current"


if [ -f "$LOG" ]; then


    tail -50 "$LOG"


else


    echo "Лог пока отсутствует"


fi



echo


echo "=== RESULT ==="


if pgrep -f "python3.*a18_sales_bot.py" >/dev/null; then

    echo "WARNING: Sales процесс ещё работает"

else

    echo "OK: старый Sales процесс удалён"

fi



if pgrep -f "python3.*a18_surzhik_bot.py" >/dev/null; then

    echo "OK: Surzhik работает"

else

    echo "ERROR: Surzhik отсутствует"

    exit 1

fi


echo

echo "A18 SURZHIK SPLIT COMPLETE"

} | tee "$REPORT"



chmod 600 "$REPORT"


echo
echo "Отчёт:"
echo "$REPORT"e
