#!/data/data/com.termux/files/usr/bin/bash
set -e

BASE="$HOME/AntiVavilon"
TOKEN=$(cat "$BASE/data/bot_token.txt")
CHAT_ID="1853566764"
HOUR=$(date +"%H")

# Очистка мусора и логов > 10MB
find "$BASE/media/" -name "*.tmp" -delete 2>/dev/null || true
find /tmp -type f -mtime +1 -delete 2>/dev/null || true

# Метрики
DISK_FREE=$(df -h "$BASE" | awk 'NR==2 {print $4}')
RAM_FREE=$(free -m | awk '/Mem:/ {print $4}')
HEALTH_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8088/mesh/health || echo "500")
STATUS_TXT="ONLINE (200 OK)"
[ "$HEALTH_CODE" != "200" ] && STATUS_TXT="СБОЙ ($HEALTH_CODE)"
TRACKS_COUNT=$(ls -1 "$BASE/media/radio/"*.mp3 2>/dev/null | wc -l)

# Определение фазы регламента
if [ "$HOUR" -ge 5 ] && [ "$HOUR" -lt 12 ]; then
    HEADER="🌅 <b>[УТРЕННИЙ ПУСК • 06:00] РАДИО-102</b>"
    PHASE="Дневной эфирный блок [DAY]"
elif [ "$HOUR" -ge 12 ] && [ "$HOUR" -lt 19 ]; then
    HEADER="☀️ <b>[ДНЕВНОЙ АУДИТ • 14:00] РАДИО-102</b>"
    PHASE="Акустический контроль [MIDDAY]"
else
    HEADER="🌙 <b>[ВЕЧЕРНИЙ РУБЕЖ • 21:00] РАДИО-102</b>"
    PHASE="Переход в ночной режим [NIGHT]"
fi

# Сборка и отправка
REPORT="${HEADER}%0A"
REPORT+="━━━━━━━━━━━━━━━━━━%0A"
REPORT+="• <b>Узел:</b> ТЧ-20 • Костанай%0A"
REPORT+="• <b>Режим:</b> $PHASE%0A"
REPORT+="• <b>Опорный строй:</b> 432 Гц (Верди)%0A"
REPORT+="• <b>Службы узла:</b> $STATUS_TXT%0A"
REPORT+="• <b>Свободно памяти:</b> RAM: ${RAM_FREE}M | Диск: ${DISK_FREE}%0A"
REPORT+="• <b>Пул треков:</b> $TRACKS_COUNT%0A"
REPORT+="━━━━━━━━━━━━━━━━━━%0A"
REPORT+="<i>Автономный контур устойчив. Контроль по расписанию.</i>"

curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
     -d "chat_id=${CHAT_ID}" \
     -d "text=${REPORT}" \
     -d "parse_mode=HTML" > /dev/null
