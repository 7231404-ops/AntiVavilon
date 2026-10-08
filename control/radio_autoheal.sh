#!/data/data/com.termux/files/usr/bin/bash
BASE_DIR="$HOME/AntiVavilon"
LOG_FILE="$BASE_DIR/logs/radio_autoheal.log"
DATE_NOW=$(date '+%Y-%m-%d %H:%M:%S')

mkdir -p "$BASE_DIR/logs"

HTTP_CODE=$(curl -s -m 3 -o /dev/null -w "%{http_code}" http://127.0.0.1:8088 || echo "000")

if [ "$HTTP_CODE" != "200" ]; then
    echo "[$DATE_NOW] ⚠️ СБОЙ: Радио-102 недоступно (HTTP $HTTP_CODE). Auto-Heal..." >> "$LOG_FILE"
    
    fuser -k 8088/tcp 2>/dev/null || true
    pkill -9 -f "tubeteika_web_radio.py" 2>/dev/null || true
    sleep 2
    
    nohup python3 "$BASE_DIR/tubeteika_web_radio.py" >> "$BASE_DIR/logs/web_radio.log" 2>&1 &
    sleep 3
    
    NEW_CODE=$(curl -s -m 3 -o /dev/null -w "%{http_code}" http://127.0.0.1:8088 || echo "000")
    if [ "$NEW_CODE" = "200" ]; then
        echo "[$DATE_NOW] 🟢 ВОССТАНОВЛЕНО: Радио-102 в эфире (HTTP 200)." >> "$LOG_FILE"
    else
        echo "[$DATE_NOW] 🔴 КРИТИЧНО: Не удалось восстановить Радио-102 (HTTP $NEW_CODE)." >> "$LOG_FILE"
    fi
fi

# Ротация лога: держим не более 1000 строк
if [ -f "$LOG_FILE" ] && [ "$(wc -l < "$LOG_FILE")" -gt 1500 ]; then
    tail -n 1000 "$LOG_FILE" > "$LOG_FILE.tmp" && mv "$LOG_FILE.tmp" "$LOG_FILE"
fi
