#!/data/data/com.termux/files/usr/bin/bash
clear
echo "=================================================="
echo "    KONTROL CONTOUR 'ANTI-VAVILON' STATUS"
echo "    Status: Core 2026 | Architecture: Cron-Active"
echo "=================================================="
DATE_NOW=$(date "+%Y-%m-%d %H:%M:%S %z")
echo "Текущее время: $DATE_NOW"
echo "--------------------------------------------------"

# 1. Проверка базы данных Mustang
DB_PATH="/data/data/com.termux/files/home/AntiVavilon/data/mustang_depot.db"
if [ -f "$DB_PATH" ]; then
    INTEGRITY=$(sqlite3 "$DB_PATH" "PRAGMA integrity_check;")
    ACTS_TOTAL=$(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM acts;")
    ACTS_ACTIVE=$(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM acts WHERE status='active';")
    EVENTS_AUDIT=$(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM event_log;")
    
    echo "Database Mustang:  [ ✅ OK ]"
    echo "├─ Целостность:    $INTEGRITY"
    echo "├─ Всего актов:    $ACTS_TOTAL"
    echo "├─ Активных актов: $ACTS_ACTIVE"
    echo "└─ Событий аудита: $EVENTS_AUDIT"
else
    echo "Database Mustang:  [ ❌ NOT FOUND ]"
fi
echo "--------------------------------------------------"

# 2. Проверка состояния A18 Music Bot (Должен быть в памяти постоянно)
BOT_PID=$(pgrep -f "a18_sales_bot.py")
if [ -n "$BOT_PID" ]; then
    echo "A18 Music Bot:     [ 🟢 ACTIVE ] (PID: $BOT_PID)"
    if [ -f "logs/a18_sales_bot.log" ]; then
        LAST_BOT_LOG=$(tail -n 1 logs/a18_sales_bot.log)
        echo "└─ Последний лог:  $LAST_BOT_LOG"
    fi
else
    echo "A18 Music Bot:     [ 🔴 DOWN ]"
fi
echo "--------------------------------------------------"

# 3. Контроль работы Оркестратора (По расписанию)
CRON_CHECK=$(crontab -l 2>/dev/null | grep "run_orchestrator.sh")
if [ -n "$CRON_CHECK" ]; then
    echo "Оркестратор Cron:  [ ✅ REGISTERED ]"
else
    echo "Оркестратор Cron:  [ ⚠️ NOT IN CRONTAB ]"
fi

# Читаем лог последнего запуска оркестратора
LOG_FILE="logs/orchestrator.log"
if [ -f "$LOG_FILE" ]; then
    LAST_SUCCESS=$(grep "Orchestrator завершил работу успешно" "$LOG_FILE" | tail -n 1)
    LAST_CHECK_TIME=$(date -r "$LOG_FILE" "+%Y-%m-%d %H:%M:%S")
    
    echo "Последний запуск:  $LAST_CHECK_TIME"
    if [ -n "$LAST_SUCCESS" ]; then
        echo "Статус проверки:   [  OK  ] (Проверка завершена успешно)"
    else
        echo "Статус проверки:   [ ⚠️ WARNING ] (Последний запуск не завершился штатно)"
    fi
else
    echo "Логи оркестратора: [ ⚠️ NO LOGS YET ]"
fi
echo "=================================================="
