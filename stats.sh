#!/bin/bash
BOT_TOKEN="***REMOVED_A18_OLD_1***"
CHAT_ID="1853566764"
DB_FILE="$HOME/AntiVavilon/a18_ledger.db"

# Считаем суммы
TOTAL_FIAT=$(sqlite3 "$DB_FILE" "SELECT COALESCE(SUM(amount), 0) FROM payment_evidence WHERE evidence_status = 'GOLD';")
FIAT_COUNT=$(sqlite3 "$DB_FILE" "SELECT COUNT(*) FROM payment_evidence WHERE evidence_status = 'GOLD';")

TOTAL_GIFTS=$(sqlite3 "$DB_FILE" "SELECT COALESCE(SUM(amount), 0) FROM gift_evidence;")
GIFTS_COUNT=$(sqlite3 "$DB_FILE" "SELECT COUNT(*) FROM gift_evidence;")

TIMESTAMP=$(date -u +"%Y-%m-%d %H:%M:%S UTC")

# Формируем отчет
MSG="📊 **A18 SOVEREIGN LEDGER REPORT**%0A"
MSG="${MSG}📅 _${TIMESTAMP}_%0A%0A"
MSG="${MSG}💵 **Фиатный доход (GOLD Evidence):**%0A"
MSG="${MSG}• Всего: **$${TOTAL_FIAT} USD** (${FIAT_COUNT} транзакций)%0A%0A"
MSG="${MSG}🎁 **Внутренний эмиссионный контур:**%0A"
MSG="${MSG}• Выписано: **${TOTAL_GIFTS} A18_CR** (${GIFTS_COUNT} сертификатов)%0A%0A"
MSG="${MSG}🟢 **Статус узла AntiVavilon:** ONLINE"

curl -s "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage?chat_id=${CHAT_ID}&text=${MSG}&parse_mode=Markdown" > /dev/null
echo "Отчет успешно сформирован и отправлен в Telegram!"
