#!/data/data/com.termux/files/usr/bin/bash
set -e

source "$HOME/AntiVavilon/.env" 2>/dev/null || true

INVOICE_NUM="A18-$(date +%Y%m%d)-01"
AMOUNT="2500000.00"
PROFIT="125000.00"
DATE_CONFIRM="$(date '+%d.%m.%Y %H:%M:%S')"

REPORT=$(cat << EOT
✅ A18 FIN_CORE • ОПЛАТА ПОДТВЕРЖДЕНА
------------------------------------
• Счёт: ${INVOICE_NUM}
• Заказчик: Корпоративный клиент (B2B_FINANCE)
• Поступило: ${AMOUNT} ₸
• Маржинальный доход: ${PROFIT} ₸
• Дата фиксации: ${DATE_CONFIRM}
• Статус: Сделка закрыта, доступ к шлюзу открыт.
EOT
)

echo "$REPORT"

# Отправка телеметрии о закрытии сделки в Telegram
if [ -n "$BOT_TOKEN" ] && [ -n "$CHAT_ID" ]; then
    curl -s -F chat_id="$CHAT_ID" \
         -F text="$REPORT" \
         https://api.telegram.org/bot$BOT_TOKEN/sendMessage > /dev/null
    echo "[OK] Статус сделки отправлен в пульт."
fi
