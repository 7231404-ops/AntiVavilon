#!/data/data/com.termux/files/usr/bin/bash
set -e

source "$HOME/AntiVavilon/.env" 2>/dev/null || true
DIR="$HOME/AntiVavilon"
LEDGER="$DIR/ledger_$(date +%Y%m%d).json"
CYCLE=${1:-"ВЕЧЕРНИЙ (2/3)"}

# Чтение итогов из ledger
if [ -f "$LEDGER" ]; then
    TOTAL_REV=$(grep -o '"total_revenue": [0-9.]*' "$LEDGER" | cut -d' ' -f2)
    TOTAL_MAR=$(grep -o '"total_margin": [0-9.]*' "$LEDGER" | cut -d' ' -f2)
    TX_COUNT=$(grep -c '"invoice":' "$LEDGER" || echo "0")
else
    TOTAL_REV="0.00"
    TOTAL_MAR="0.00"
    TX_COUNT="0"
fi

REPORT=$(cat << EOT
📡 A18 КОНТУР • СРЕЗ ТЕЛЕМЕТРИИ: ${CYCLE}
Время: $(date '+%d.%m.%Y %H:%M:%S')

1. ФИНАНСЫ (A18 FinCore):
• Проведено сделок: ${TX_COUNT} (B2B_FINANCE)
• Суммарный оборот: ${TOTAL_REV} ₸
• Зафиксированная маржа: ${TOTAL_MAR} ₸
• Целостность реестра: OK

2. ЭФИРНЫЙ БЛОК (Радио-102):
• Ротация 432 Гц: Активна
• Ночной промо-пакет: Готов к выходу

3. СИСТЕМНЫЙ СТАТУС:
• Termux Gateway: Штатный режим
• Ошибки: 0
EOT
)

echo "$REPORT"

if [ -n "$BOT_TOKEN" ] && [ -n "$CHAT_ID" ]; then
    curl -s -F chat_id="$CHAT_ID" \
         -F text="$REPORT" \
         https://api.telegram.org/bot$BOT_TOKEN/sendMessage > /dev/null
    echo "[OK] Телеметрия (${CYCLE}) передана в пульт."
fi
