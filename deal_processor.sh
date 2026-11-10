#!/data/data/com.termux/files/usr/bin/bash
set -e

source "$HOME/AntiVavilon/.env" 2>/dev/null || true
DIR="$HOME/AntiVavilon"
LEDGER="$DIR/ledger_$(date +%Y%m%d).json"

AMOUNT=${1:-2500000.00}
CLIENT_TYPE=${2:-"B2B_FINANCE"}

# Расчёт маржи (5% при сумме > 1M, иначе 8%)
MARGIN=$(awk -v amt="$AMOUNT" 'BEGIN { rate = (amt > 1000000) ? 0.05 : 0.08; printf "%.2f", amt * rate }')

# Определение следующего порядкового номера инвойса
COUNT=$(ls "$DIR"/invoice_A18-$(date +%Y%m%d)-*.txt 2>/dev/null | wc -l)
NEXT_NUM=$((COUNT + 1))
INV_ID=$(printf "A18-%s-%02d" "$(date +%Y%m%d)" "$NEXT_NUM")
DATE_NOW="$(date '+%d.%m.%Y %H:%M:%S')"

# 1. Запись текстового инвойса
INV_FILE="$DIR/invoice_${INV_ID}.txt"
cat << EOT > "$INV_FILE"
============================================================
              СЧЁТ НА ОПЛАТУ № ${INV_ID}
                 от $(date '+%d.%m.%Y') г.
============================================================
Поставщик: A18 FinCore / Суверенный расчётный контур
Клиент: Корпоративный заказчик (${CLIENT_TYPE} #${NEXT_NUM})
Сумма: ${AMOUNT} KZT (НДС не облагается)
Статус: PAID
============================================================
EOT

# 2. Уведомление пульта Telegram
if [ -n "$BOT_TOKEN" ] && [ -n "$CHAT_ID" ]; then
    MSG="✅ A18 FIN_CORE • СДЕЛКА АВТОМАТИЗИРОВАНА
• Счёт: ${INV_ID}
• Клиент: ${CLIENT_TYPE} #${NEXT_NUM}
• Сумма: ${AMOUNT} ₸
• Маржа: ${MARGIN} ₸
• Статус: PAID (${DATE_NOW})"
    
    curl -s -F chat_id="$CHAT_ID" -F text="$MSG" \
         https://api.telegram.org/bot$BOT_TOKEN/sendMessage > /dev/null
fi

echo "[OK] Сделка ${INV_ID} проведена. Сумма: ${AMOUNT} ₸ | Маржа: ${MARGIN} ₸"
