#!/usr/bin/env bash
# ==============================================================================
# SHERIFF WATCHDOG v4.0 (AntiVavilon Self-Healing & Backup Guardian)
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
if ! pgrep -x crond >/dev/null; then
    echo "[${TIMESTAMP}] crond остановлен. Перезапуск..." >> "${LOG_DIR}/watchdog.log"
    crond
fi

# 3. Контроль Ingress Шлюза (aiohttp :8765)
if ! pgrep -f "commercial.gateway.bot_showcase" >/dev/null; then
    echo "[${TIMESTAMP}] Шлюз bot_mesh_gateway лежит. Авто-подъем..." >> "${LOG_DIR}/watchdog.log"
    nohup python3 "${BASE_DIR}/scripts/bot_showcase" >> "${LOG_DIR}/bot_mesh.log" 2>&1 &
    send_alert "Рестарт сервиса: Ingress Gateway (bot_showcase)"
fi

# 4. Контроль Telegram Poller
if ! pgrep -f "telegram_remote.py" >/dev/null; then
    echo "[${TIMESTAMP}] Telegram Poller остановлен. Авто-подъем..." >> "${LOG_DIR}/watchdog.log"
    nohup python3 "${BASE_DIR}/tch20_v2/scripts/telegram_tch20_v2/poller.py" >> "${LOG_DIR}/poller.log" 2>&1 &
fi

# 5. Сторож казначейских слепков (Watchdog снапшотов)
LATEST_BACKUP=$(ls -t "${BACKUP_DIR}"/tch20_treasury_snapshot_*.tar.gz 2>/dev/null | head -n 1)

if [ -z "${LATEST_BACKUP}" ]; then
    send_alert "КРИТИЧЕСКИЙ СБОЙ: В ${BACKUP_DIR} отсутствуют снапшоты казначейства!"
else
    # Проверка возраста последнего снапшота (в секундах)
    LAST_MOD=$(stat -c %Y "${LATEST_BACKUP}" 2>/dev/null || stat -f %m "${LATEST_BACKUP}")
    NOW=$(date +%s)
    AGE_HOURS=$(( (NOW - LAST_MOD) / 3600 ))

    # Если бэкап старше 26 часов (пропущен регламент 20:55)
    if [ "${AGE_HOURS}" -ge 26 ]; then
        send_alert "ПРОПУСК РЕГЛАМЕНТА: Крайний снапшот старше ${AGE_HOURS}ч! (${LATEST_BACKUP##*/})"
    fi
fi

# 6. Обновление локальной карточки пульса
python3 "$HOME/AntiVavilon/scripts/sheriff_pulse.py" > "$HOME/AntiVavilon/var/PULSE.txt" 2>&1
