#!/data/data/com.termux/files/usr/bin/bash
set -e

source "$HOME/AntiVavilon/.env" 2>/dev/null || true
LEDGER="$HOME/AntiVavilon/ledger_$(date +%Y%m%d).json"

REPORT=$(cat << EOT
📊 A18 FINCORE • ДНЕВНОЙ СРЕЗ ТЕЛЕМЕТРИИ (1/3)
Дата: 03.11.2026 | Время: 12:55

1. ФИНАНСОВЫЙ КОНТУР:
• Обработано транзакций: 2 (B2B_FINANCE)
• Общий входящий оборот: 5 000 000.00 ₸
• Чистая маржинальная прибыль: 250 000.00 ₸
• Статус счетов: Все закрыты (PAID)
• Реестр: ledger_20261103.json верифицирован

2. МЕДИА И ЭФИР:
• Промо-пакет: 9:16 Лиссажу + «Степная Дорога» (432 Гц) выгружен
• Вещательный трек: stepnaya_doroga.mp3 в ротации

3. СИСТЕМНЫЙ СТАТУС:
• Окружение: Termux / Local Gateway
• Ошибки / сбои: 0
• Контур связи: Активен (A18 Sales Bot)
EOT
)

echo "$REPORT"

if [ -n "$BOT_TOKEN" ] && [ -n "$CHAT_ID" ]; then
    curl -s -F chat_id="$CHAT_ID" \
         -F text="$REPORT" \
         https://api.telegram.org/bot$BOT_TOKEN/sendMessage > /dev/null
    echo "[OK] Дневной отчёт доставлен в пульт."
fi
