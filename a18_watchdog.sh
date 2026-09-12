#!/data/data/com.termux/files/usr/bin/bash

REPO_DIR="$HOME/AntiVavilon"
LOG_FILE="$REPO_DIR/logs/watchdog.log"
mkdir -p "$REPO_DIR/logs"

check_and_restart() {
    local PROCESS_PATTERN="$1"
    local START_COMMAND="$2"
    local SERVICE_NAME="$3"

    if ! pgrep -f "$PROCESS_PATTERN" > /dev/null 2>&1; then
        local TS=$(date '+%Y-%m-%d %H:%M:%S')
        echo "[$TS] [ALERT] Служба '$SERVICE_NAME' остановлена. Выполняю перезапуск..." >> "$LOG_FILE"
        cd "$REPO_DIR" && eval "$START_COMMAND" >> "$LOG_FILE" 2>&1 &
        echo "[$TS] [OK] Служба '$SERVICE_NAME' перезапущена (PID: $!)." >> "$LOG_FILE"
    fi
}

# 1. Контроль Telegram-бота
check_and_restart "python.*a18_bot.py" "python a18_bot.py" "Telegram Bot"

# 2. Контроль медиа-вещания «Радио-102» (если запуск отдельным скриптом)
# check_and_restart "python.*radio_streamer.py" "python radio_streamer.py" "Radio 102"

