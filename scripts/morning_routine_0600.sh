#!/data/data/com.termux/files/usr/bin/bash
set -e

BASE="$HOME/AntiVavilon"
TOKEN=$(cat "$BASE/data/bot_token.txt")
CHAT_ID="1853566764"

# 1. Автоматическая очистка временного мусора
find "$BASE/media/" -name "*.tmp" -delete 2>/dev/null || true
find /tmp -type f -mtime +1 -delete 2>/dev/null || true

# 2. Мониторинг ресурсов (Диск и ОЗУ)
DISK_FREE=$(df -h "$BASE" | awk 'NR==2 {print $4}')
RAM_FREE=$(free -m | awk '/Mem:/ {print $4}')

# 3. Проверка службы вещания
HEALTH_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8088/mesh/health || echo "500")
STATUS_TXT="200 OK (ONLINE)"
if [ "$HEALTH_CODE" != "200" ]; then
    STATUS_TXT="СБОЙ ($HEALTH_CODE) — Требуется перезапуск"
fi

# 4. Подсчет активного пула
TRACKS_COUNT=$(ls -1 "$BASE/media/radio/"*.mp3 2>/dev/null | wc -l)

# 5. Формирование рапорта
REPORT="🌅 <b>[УТРЕННИЙ ПУСК • 06:00] РАДИО-102</b>%0A"
REPORT+="━━━━━━━━━━━━━━━━━━%0A"
REPORT+="• <b>Узел:</b> ТЧ-20 • Костанай%0A"
REPORT+="• <b>Эфир:</b> Переход на утренний блок [DAY]%0A"
REPORT+="• <b>Строй:</b> 432 Гц (Вердиевский камертон)%0A"
REPORT+="• <b>Статус вещания:</b> $STATUS_TXT%0A"
REPORT+="• <b>Свободно на диске:</b> $DISK_FREE%0A"
REPORT+="• <b>Свободно ОЗУ:</b> ${RAM_FREE} МБ%0A"
REPORT+="• <b>Треков в пуле:</b> $TRACKS_COUNT%0A"
REPORT+="━━━━━━━━━━━━━━━━━━%0A"
REPORT+="<i>Автономный контур активен. Чистка кэша выполнена.</i>"

# 6. Отправка в Telegram
curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
     -d "chat_id=${CHAT_ID}" \
     -d "text=${REPORT}" \
     -d "parse_mode=HTML" > /dev/null

echo "[OK] Утренний регламент 06:00 отработан успешно."
