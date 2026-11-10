#!/data/data/com.termux/files/usr/bin/bash
# Автономная телеметрия узла AntiVavilon с отправкой в канал управления

HOME_DIR="/data/data/com.termux/files/home"
SVC_DIR="/data/data/com.termux/files/usr/var/service"
DATE=$(date "+%Y-%m-%d %H:%M:%S")

# Извлечение токена и Chat ID без кавычек
TOKEN=$(grep -E '^(BOT_TOKEN|TELEGRAM_BOT_TOKEN)=' "$HOME_DIR/AntiVavilon/config/.telegram.env" "$HOME_DIR/AntiVavilon/.control_channel.env" 2>/dev/null | head -n1 | cut -d'=' -f2 | tr -d '\"'\'' ')
CHAT_ID=$(grep -E '^(CHAT_ID|TELEGRAM_CHAT_ID|ADMIN_CHAT_ID)=' "$HOME_DIR/AntiVavilon/config/.telegram.env" "$HOME_DIR/AntiVavilon/.control_channel.env" 2>/dev/null | head -n1 | cut -d'=' -f2 | tr -d '\"'\'' ')

# Сбор метрик
STATUS_RADIO=$(curl -s http://127.0.0.1:8088/stats 2>/dev/null || echo "DOWN")
SVC_FAIL=$(sv status $SVC_DIR/* 2>/dev/null | grep -E "fail|down" | wc -l)
SVC_TOTAL=$(ls -d $SVC_DIR/*/ 2>/dev/null | wc -l)
LA=$(uptime 2>/dev/null | awk -F'load average:' '{print $2}' | sed 's/^[ \t]*//' || echo "N/A")
[ -z "$LA" ] && LA="N/A"
MEM_FREE=$(free -m | awk '/Mem:/ {print $7 " MB"}')

# Формирование отчета
REPORT="📊 [AntiVavilon Node Report]
🕒 Время: $DATE
🟢 Службы в строю: $((SVC_TOTAL - SVC_FAIL))/$SVC_TOTAL
📻 Радио (8088): $STATUS_RADIO
💾 ОЗУ свободно: $MEM_FREE
⚡ Нагрузка (LA): $LA"

echo "$REPORT"

# Отправка в канал управления
if [ -n "$TOKEN" ] && [ -n "$CHAT_ID" ]; then
    curl -s -X POST "https://api.telegram.org/bot$TOKEN/sendMessage" \
        -d "chat_id=$CHAT_ID" \
        --data-urlencode "text=$REPORT" > /dev/null 2>&1
fi
