#!/bin/bash

case "$1" in
    auto)
        pkill -f autodj.py 2>/dev/null
        pkill mpv 2>/dev/null
        nohup python3 ~/AntiVavilon/autodj.py > ~/AntiVavilon/autodj.log 2>&1 &
        echo "🤖 [AutoDJ] Автоматический эфир включен!"
        ;;
    stop)
        pkill -f autodj.py 2>/dev/null
        pkill mpv 2>/dev/null
        echo "⏹️ Автопилот и вещание остановлены."
        ;;
    status)
        if pgrep -f "autodj.py" > /dev/null; then
            echo "🟢 AutoDJ активен (Ротация по часам работает)"
        else
            echo "🔴 AutoDJ выключен"
        fi
        if pgrep -x "mpv" > /dev/null; then
            echo "🔊 Плеер играет (PID: $(pgrep -x mpv))"
        fi
        ;;
    log)
        tail -n 20 ~/AntiVavilon/autodj.log
        ;;
    *)
        echo "Использование: radio {auto|stop|status|log}"
        ;;
esac
