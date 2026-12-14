#!/data/data/com.termux/files/usr/bin/bash

LOG_FILE="$HOME/AntiVavilon/data/telemetry.log"
mkdir -p "$(dirname "$LOG_FILE")"

TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# 1. Проверка ответа веб-сервера и аудиопотока
HTTP_WEB=$(curl -s -o /dev/null -w "%{http_code}" --max-time 3 http://127.0.0.1:8767/)
HTTP_STREAM=$(curl -s -I --max-time 3 http://127.0.0.1:8767/stream | grep -m1 "HTTP/" | awk '{print $2}')
[ -z "$HTTP_STREAM" ] && HTTP_STREAM="DOWN"

# 2. Суммарный объем RSS (колонка 6 в ps aux) ключевых процессов в КБ
TOTAL_RSS_KB=$(ps aux | grep -E "tubeteika|ffmpeg|cloudflared|crond" | grep -v grep | awk '{sum+=$6} END {print sum+0}')
TOTAL_RSS_MB=$(( TOTAL_RSS_KB / 1024 ))

# 3. Контроль расписания спецэфира в crontab
if crontab -l 2>/dev/null | grep -q "special_galtsev"; then
    TIMER_STATUS="CRON_ARMED(21:00)"
else
    TIMER_STATUS="CRON_OFF"
fi

# 4. Количество треков в текущем плейлисте
PLAYLIST_CNT=$(wc -l < "$HOME/AntiVavilon/current_playlist.txt" 2>/dev/null || echo 0)

RECORD="[$TIMESTAMP] WEB:$HTTP_WEB | STREAM:$HTTP_STREAM | RSS:${TOTAL_RSS_MB}MB | TIMER:$TIMER_STATUS | TRACKS:$PLAYLIST_CNT"

echo "$RECORD" >> "$LOG_FILE"
echo "$RECORD"
