#!/bin/bash
cd ~/AntiVavilon

case "$1" in
    start)
        termux-wake-lock
        python3 a18_health_auditor.py 2>/dev/null || true
        nohup python3 run_a18_live.py >> a18_daemon.log 2>&1 &
        nohup ./watchdog_a18.sh >> watchdog.log 2>&1 &
        nohup python3 a18_server_8888.py >> server_8888.log 2>&1 &
        ;;
    stop)
        pkill -f "run_a18_live.py"
        pkill -f "watchdog_a18.sh"
        pkill -f "a18_server_8888.py"
        echo "[A18 Systems] 🛑 Все фоновые службы остановлены."
        ;;
    status)
        echo "=== [A18 SYSTEMS STATUS] ==="
        python3 a18_battery_guard.py 2>/dev/null || true
        echo "Активные процессы:"
        ps aux | grep -E "run_a18_live|watchdog_a18|a18_server_8888" | grep -v grep
        ;;
    logs)
        tail -n 25 a18_daemon.log 2>/dev/null || echo "Лог a18_daemon.log пока пуст"
        ;;
    backup)
        python3 a18_auto_backup.py
        ;;
    report)
        python3 a18_tg_reporter.py
        ;;
    *)
        echo "Использование: ./a18_control.sh {start|stop|status|logs|backup|report}"
        ;;
esac
