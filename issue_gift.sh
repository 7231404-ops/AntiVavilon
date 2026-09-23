#!/bin/bash
BOT_TOKEN="***REMOVED_A18_OLD_1***"
CHAT_ID="1853566764"
DB_FILE="$HOME/AntiVavilon/a18_ledger.db"

RECIPIENT="${1:-Иван_Иванов}"
AMOUNT="${2:-50}"
GIFT_TYPE="${3:-СЕРТИФИКАТ_СУВЕРЕНИТЕТА}"

GIFT_ID="gift_a18_$(date +%s)_$((RANDOM % 1000))"
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

# 1. Фиксация в локальном реестре (is_monetary = 0)
sqlite3 "$DB_FILE" "INSERT INTO gift_evidence VALUES (
  '$GIFT_ID', '$RECIPIENT', $AMOUNT, '$GIFT_TYPE', 
  0, 'ISSUED', '$TIMESTAMP', 'Davydov_SP'
);"

# 2. Формирование сообщения
MSG="🎁 **A18 GIFT ISSUED**%0A%0A"
MSG="${MSG}👤 **Получатель:** ${RECIPIENT}%0A"
MSG="${MSG}💎 **Номинал:** ${AMOUNT} A18-CREDITS%0A"
MSG="${MSG}📜 **Тип:** ${GIFT_TYPE}%0A"
MSG="${MSG}🆔 **ID:** ${GIFT_ID}%0A"
MSG="${MSG}⚡ **Статус:** ISSUED (Non-monetary)"

# 3. Отправка в Telegram
curl -s "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage?chat_id=${CHAT_ID}&text=${MSG}&parse_mode=Markdown" > /dev/null

echo "Подарок '$GIFT_TYPE' на $AMOUNT единиц успешно выписан для $RECIPIENT!"
