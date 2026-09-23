#!/data/data/com.termux/files/usr/bin/bash
BASE_DIR="/data/data/com.termux/files/home/AntiVavilon"
ENV_FILE="$BASE_DIR/.env"
DB="$BASE_DIR/data/mustang_depot.db"
LOG="$BASE_DIR/logs/healer.log"

# === АВТО-ПОДХВАТ ТОКЕНА И CHAT_ID ===
if [ -f "$ENV_FILE" ]; then
    TG_TOKEN=$(grep -E "^(TELEGRAM_BOT_TOKEN|BOT_TOKEN|TG_TOKEN)=" "$ENV_FILE" | head -n 1 | cut -d '=' -f2- | tr -d '"' | tr -d "'" | tr -d '\r\n')
    TG_CHAT=$(grep -E "^(ADMIN_CHAT_ID|TELEGRAM_ADMIN_ID|TG_CHAT)=" "$ENV_FILE" | head -n 1 | cut -d '=' -f2- | tr -d '"' | tr -d "'" | tr -d '\r\n')
fi
TG_TOKEN="${TG_TOKEN:-8197779777:AAHxxxxxx_YOUR_TOKEN}"
TG_CHAT="${TG_CHAT:-YOUR_CHAT_ID}"

# === СИСТЕМНЫЕ МЕТРИКИ ===
UPTIME=$(uptime -p | sed 's/up //')
DISK=$(df -h /data | tail -1 | awk '{print $5 " (свободно " $4 ")"}')
RAM=$(free -h | awk '/^Mem:/{print $7 " доступно / " $2 " всего"}')
SWAP=$(free -h | awk '/^Swap:/{print $3 " занято / " $2 " всего"}')

# === БИЗНЕС-МЕТРИКИ ===
TODAY=$(date +%F)
if [ -f "$DB" ]; then
    LEADS=$(sqlite3 "$DB" "SELECT COUNT(*) FROM leads WHERE date(created_at)='$TODAY';" 2>/dev/null | tr -d '\r\n')
    ORDERS=$(sqlite3 "$DB" "SELECT COUNT(*) FROM orders WHERE date(created_at)='$TODAY';" 2>/dev/null | tr -d '\r\n')
else
    LEADS="Н/Д"
    ORDERS="Н/Д"
fi
LEADS=${LEADS:-0}
ORDERS=${ORDERS:-0}

# === АНАЛИЗ РЕСТАРТОВ (Строго одно число) ===
RESTARTS=$(grep "$TODAY" "$LOG" 2>/dev/null | grep -E "Рестарт|RESTART" | wc -l | awk '{print $1}' | tr -d '\r\n')
RESTARTS=${RESTARTS:-0}

if [ "$RESTARTS" -ge 10 ]; then
    HEALTH="🔴 КРИТИЧЕСКИЙ ($RESTARTS сбоев)"
elif [ "$RESTARTS" -gt 0 ]; then
    HEALTH="🟡 ВНИМАНИЕ ($RESTARTS рестартов)"
else
    HEALTH="🟢 ИДЕАЛЬНО (0 сбоев)"
fi

# === ФОРМИРОВАНИЕ СООБЩЕНИЯ ===
MSG="📊 <b>A18 СУТОЧНЫЙ ДАЙДЖЕСТ</b> ($TODAY)%0A%0A⏱️ <b>Uptime:</b> $UPTIME%0A💾 <b>Диск:</b> $DISK%0A🧠 <b>RAM:</b> $RAM%0A📦 <b>Swap:</b> $SWAP%0A%0A📈 <b>Лидов:</b> $LEADS%0A💰 <b>Заказов:</b> $ORDERS%0A%0A🔄 <b>Рестартов:</b> $RESTARTS%0A🛡️ <b>Состояние:</b> $HEALTH"

# === ОТПРАВКА ===
if [[ "$TG_TOKEN" != *"YOUR_TOKEN"* && "$TG_CHAT" != *"YOUR_CHAT_ID"* ]]; then
    curl -s -X POST "https://api.telegram.org/bot${TG_TOKEN}/sendMessage" -d "chat_id=${TG_CHAT}" -d "text=${MSG}" -d "parse_mode=HTML" > /dev/null
    echo "[$(date)] Daily digest sent successfully" >> "$LOG"
else
    echo "[$(date)] Ошибка: TG_TOKEN или TG_CHAT не настроены в .env" >> "$LOG"
fi
