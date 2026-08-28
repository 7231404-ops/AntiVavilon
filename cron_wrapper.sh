#!/bin/bash
TASK_NAME="$1"
shift

STATE_DIR="$HOME/AntiVavilon/runtime/states"
mkdir -p "$STATE_DIR" "$HOME/AntiVavilon/logs"

# Имя файла состояния для задачи
SAFE_NAME=$(echo "$TASK_NAME" | tr ' ' '_')
FAIL_FILE="$STATE_DIR/${SAFE_NAME}.fails"
LOCK_FILE="$STATE_DIR/${SAFE_NAME}.lock"

# Проверка режима Circuit Breaker (cooldown 30 минут = 1800 сек)
if [ -f "$LOCK_FILE" ]; then
    LOCK_TIME=$(cat "$LOCK_FILE")
    NOW=$(date +%s)
    if [ $((NOW - LOCK_TIME)) -lt 1800 ]; then
        echo "{\"task\": \"$TASK_NAME\", \"status\": -1, \"duration\": 0, \"timestamp\": $NOW, \"note\": \"circuit_broken\"}" >> "$HOME/AntiVavilon/logs/cron_metrics.log"
        exit 0
    else
        rm -f "$LOCK_FILE"
        echo 0 > "$FAIL_FILE"
    fi
fi

START_TIME=$(date +%s)
"$@"
EXIT_CODE=$?
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))

if [ $EXIT_CODE -ne 0 ]; then
    FAILS=$(($(cat "$FAIL_FILE" 2>/dev/null || echo 0) + 1))
    echo "$FAILS" > "$FAIL_FILE"

    if [ "$FAILS" -ge 3 ]; then
        date +%s > "$LOCK_FILE"
        if [ -f "$HOME/AntiVavilon/send_tg_alert.sh" ]; then
            bash "$HOME/AntiVavilon/send_tg_alert.sh" "🚫 <b>CIRCUIT BREAKER:</b> <code>${TASK_NAME}</code> упал 3 раза подряд. Задача приостановлена на 30 минут."
        fi
    else
        if [ -f "$HOME/AntiVavilon/send_tg_alert.sh" ]; then
            bash "$HOME/AntiVavilon/send_tg_alert.sh" "🚨 <b>CRON FAIL:</b> <code>${TASK_NAME}</code> (Попытка ${FAILS}/3)%0AКод: ${EXIT_CODE}%0AДлительность: ${DURATION}с"
        fi
    fi
else
    # Сброс счетчика при успешном выполнении
    echo 0 > "$FAIL_FILE"
fi

echo "{\"task\": \"$TASK_NAME\", \"status\": $EXIT_CODE, \"duration\": $DURATION, \"timestamp\": $(date +%s)}" >> "$HOME/AntiVavilon/logs/cron_metrics.log"
