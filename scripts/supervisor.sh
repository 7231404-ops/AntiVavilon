#!/usr/bin/env bash
# ==============================================================================
# SHERIFF WATCHDOG v4.2 (AntiVavilon Self-Healing, Radio & Treasury Guardian)
# ==============================================================================
BASE_DIR="$HOME/AntiVavilon"
LOG_DIR="${BASE_DIR}/var/logs"
BACKUP_DIR="${BASE_DIR}/backups/treasury"
mkdir -p "${LOG_DIR}"

TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# 1. Загрузка конфигурации для алертов
[ -f "${BASE_DIR}/tch20_v2/config/node.env" ] && source "${BASE_DIR}/tch20_v2/config/node.env"

send_alert() {
    local text="$1"
    echo "[${TIMESTAMP}] ALERT: ${text}" >> "${LOG_DIR}/watchdog.log"
    if [ -n "${TELEGRAM_BOT_TOKEN:-}" ] && [ -n "${SHERIFF_CHAT_ID:-}" ]; then
        curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
            -d "chat_id=${SHERIFF_CHAT_ID}" \
            -d "text=🚨 <b>SHERIFF WATCHDOG ALERT</b>%0A${text}" \
            -d "parse_mode=HTML" >/dev/null 2>&1 || true
    fi
}

# 2. Контроль демона расписания CROND
if ! pgrep -f crond >/dev/null; then
    echo "[${TIMESTAMP}] crond остановлен. Перезапуск..." >> "${LOG_DIR}/watchdog.log"
    crond
fi

# 3. Контроль Ingress Шлюза
if ! pgrep -f "commercial/gateway/bot_showcase" >/dev/null; then
    echo "[${TIMESTAMP}] Шлюз bot_mesh_gateway лежит. Авто-подъем..." >> "${LOG_DIR}/watchdog.log"
    nohup python3 "${BASE_DIR}/commercial/gateway/bot_showcase.py" >> "${LOG_DIR}/bot_mesh.log" 2>&1 &
    send_alert "Рестарт сервиса: Ingress Gateway (bot_showcase)"
fi

# 4. Контроль Telegram Poller
if ! pgrep -f "telegram_remote.py" >/dev/null; then
    echo "[${TIMESTAMP}] Telegram Poller остановлен. Авто-подъем..." >> "${LOG_DIR}/watchdog.log"
    nohup python3 "${BASE_DIR}/tch20_v2/scripts/telegram_tch20_v2/poller.py" >> "${LOG_DIR}/poller.log" 2>&1 &
fi

# 5. Контроль Радиовещания ТЧ-20 (tubeteika_web_radio)
if ! pgrep -f "tubeteika_web_radio.py" >/dev/null; then
    echo "[${TIMESTAMP}] Радиосервер tubeteika лежит. Авто-подъем..." >> "${LOG_DIR}/watchdog.log"
    nohup python3 "${BASE_DIR}/tubeteika_web_radio.py" >> "${BASE_DIR}/logs/web_radio.log" 2>&1 &
    send_alert "Рестарт сервиса: Tubeteika Web Radio (:8088)"
fi

# 6. Контроль Генератора Времени и Погоды (tubeteika_cron_scheduler)
if ! pgrep -f "tubeteika_cron_scheduler.py" >/dev/null; then
    echo "[${TIMESTAMP}] Демон маяка tubeteika_cron_scheduler остановлен. Авто-подъем..." >> "${LOG_DIR}/watchdog.log"
    nohup python3 "${BASE_DIR}/tubeteika_cron_scheduler.py" >> "${BASE_DIR}/logs/radio_beacon.log" 2>&1 &
    send_alert "Рестарт сервиса: Radio Beacon Scheduler (UTC+5)"
fi

# 7. Контроль Cloudflare Tunnel
if ! pgrep -x cloudflared >/dev/null; then
    echo "[${TIMESTAMP}] Туннель cloudflared остановлен. Авто-подъем..." >> "${LOG_DIR}/watchdog.log"
    nohup cloudflared tunnel --config ~/.cloudflared/config.yml run >> "${BASE_DIR}/logs/cf_tunnel.log" 2>&1 &
    send_alert "Рестарт сервиса: Cloudflare Ingress Tunnel"
fi

# 8. Сторож казначейских слепков (Watchdog снапшотов)
LATEST_BACKUP=$(ls -t "${BACKUP_DIR}"/tch20_treasury_snapshot_*.tar.gz 2>/dev/null | head -n 1)

if [ -z "${LATEST_BACKUP}" ]; then
    send_alert "КРИТИЧЕСКИЙ СБОЙ: В ${BACKUP_DIR} отсутствуют снапшоты казначейства!"
else
    LAST_MOD=$(stat -c %Y "${LATEST_BACKUP}" 2>/dev/null || stat -f %m "${LATEST_BACKUP}")
    NOW=$(date +%s)
    AGE_HOURS=$(( (NOW - LAST_MOD) / 3600 ))

    if [ "${AGE_HOURS}" -ge 26 ]; then
        send_alert "ПРОПУСК РЕГЛАМЕНТА: Крайний снапшот старше ${AGE_HOURS}ч! (${LATEST_BACKUP##*/})"
    fi
fi

# 9. Обновление локальной карточки пульса
python3 "$HOME/AntiVavilon/scripts/sheriff_pulse.py" > "$HOME/AntiVavilon/var/PULSE.txt" 2>&1

# 10. Защита от Low Memory (OOM Killer Guard)
MEM_AVAILABLE_KB=$(awk '/MemAvailable/ {print $2}' /proc/meminfo 2>/dev/null || echo 999999)
if [ "${MEM_AVAILABLE_KB}" -lt 200000 ]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ПРЕДУПРЕЖДЕНИЕ: Критически мало RAM (${MEM_AVAILABLE_KB} kB). Очистка..." >> "${LOG_DIR}/watchdog.log"
    # Если ffmpeg раздулся по памяти, мягко перезапускаем радио
    if ps -eo rss,cmd --sort=-rss | head -n 3 | grep -q "ffmpeg"; then
        sv restart tubeteika-8088 >> "${LOG_DIR}/watchdog.log" 2>&1
    fi
fi

# 11. Санитарная очистка кэша переходов (Media Cache Hygiene)
CACHE_DIR="${BASE_DIR}/media/cache"
if [ -d "${CACHE_DIR}" ]; then
    # Удаляем зависшие временные файлы
    rm -f "${CACHE_DIR}"/*.tmp.mp3 2>/dev/null || true

    # Удаляем кэшированные переходы старше 3 дней
    find "${CACHE_DIR}" -type f -name "xf_*.mp3" -mtime +3 -delete 2>/dev/null || true

    # Страховка по объёму: если кэш > 150 МБ, чистим старые файлы
    CACHE_SIZE_KB=$(du -sk "${CACHE_DIR}" 2>/dev/null | awk '{print $1}')
    if [ -n "${CACHE_SIZE_KB}" ] && [ "${CACHE_SIZE_KB}" -gt 153600 ]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Очистка кэша переходов по лимиту объема (${CACHE_SIZE_KB} kB)..." >> "${LOG_DIR}/watchdog.log"
        find "${CACHE_DIR}" -type f -name "xf_*.mp3" -exec ls -t {} + | tail -n +50 | xargs -r rm -f 2>/dev/null || true
    fi
fi

# 12. Мониторинг очереди incoming (Stuck Orders Guard)
INCOMING_DIR="${BASE_DIR}/media/incoming"
if [ -d "${INCOMING_DIR}" ]; then
    STUCK=$(find "${INCOMING_DIR}" -maxdepth 1 -name "*.mp3" -mmin +60 2>/dev/null)
    if [ -n "${STUCK}" ]; then
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] ПРЕДУПРЕЖДЕНИЕ: Залипшие файлы в incoming (>60 мин):" >> "${LOG_DIR}/watchdog.log"
        echo "${STUCK}" >> "${LOG_DIR}/watchdog.log"
    fi
fi
