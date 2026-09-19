#!/data/data/com.termux/files/usr/bin/bash
cd ~/AntiVavilon

# Ключевые сервисы узла

for s in "${SERVICES[@]}"; do
    if ! pgrep -f "$s" > /dev/null; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] [CRITICAL] $s упал! Перезапуск..." >> watchdog.log
        nohup python "$s" >> "${s%.py}.log" 2>&1 &
    fi
done
