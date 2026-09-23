#!/data/data/com.termux/files/usr/bin/bash

# Каталог проекта и логов
DIR="$HOME/AntiVavilon"
LOG="$DIR/logs/zeno_guard.log"
mkdir -p "$DIR/logs"

# Ротация лога, если превысил 500 КБ
if [ -f "$LOG" ] && [ $(stat -c%s "$LOG" 2>/dev/null || echo 0) -gt 512000 ]; then
    tail -n 100 "$LOG" > "$LOG.tmp" && mv "$LOG.tmp" "$LOG"
fi

# Проверяем, жив ли вещательный процесс (ai_gateway / ffmpeg поток)
PID=$(pgrep -f "python3.*ai_gateway|ffmpeg.*stream-179\.zeno\.fm" | head -n 1)

if [ -z "$PID" ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [WARN] Поток Zeno не обнаружен. Перезапуск..." >> "$LOG"
    
    # Запуск вещательного модуля (если есть dedicated скрипт стрима)
    if [ -f "$DIR/ai_gateway.py" ]; then
        nohup python3 -u "$DIR/ai_gateway.py" >> "$DIR/logs/gateway.log" 2>&1 &
    fi
else
    # Процесс жив, пинг шлюза
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [OK] Аплинк стабилен (PID: $PID)" >> "$LOG"
fi
