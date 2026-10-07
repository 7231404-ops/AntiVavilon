#!/data/data/com.termux/files/usr/bin/bash
BASE_DIR="$HOME/AntiVavilon"
LOG_DIR="$BASE_DIR/logs"
mkdir -p "$LOG_DIR"
termux-wake-lock 2>/dev/null

while true; do
    # Самолечение реестра и сокетов
    python3 "$BASE_DIR/a18_auto_healer.py" >> "$LOG_DIR/healer.log" 2>&1

    # Самообучение профилей
    python3 "$BASE_DIR/a18_learner.py" >> "$LOG_DIR/learner.log" 2>&1

    # Защита процессов: дашборд и бот
    if ! pgrep -f "a18_web_dashboard.py" > /dev/null; then
        nohup python3 "$BASE_DIR/a18_web_dashboard.py" >> "$LOG_DIR/dashboard.log" 2>&1 &
    fi
    if ! pgrep -f "tg_remote_control.py" > /dev/null; then
        nohup python3 "$BASE_DIR/tg_remote_control.py" >> "$LOG_DIR/tg_remote.log" 2>&1 &
    fi

    # Плановые отчеты (08:00, 14:00, 20:00)
    python3 "$BASE_DIR/a18_scheduler.py" >> "$LOG_DIR/scheduler.log" 2>&1

    sleep 30
done
