#!/data/data/com.termux/files/usr/bin/bash
set -e

source "$HOME/AntiVavilon/.env" 2>/dev/null || true

INVOICE_NUM="A18-$(date +%Y%m%d)-01"
DATE_NOW="$(date '+%d.%m.%Y')"
FILE="$HOME/AntiVavilon/invoice_${INVOICE_NUM}.txt"

# Формирование полного финансового документа
cat << EOT > "$FILE"
============================================================
              СЧЁТ НА ОПЛАТУ № ${INVOICE_NUM}
                    от ${DATE_NOW} г.
============================================================
Поставщик: A18 FinCore / Суверенный расчётный контур
БИН/ИИН: [УКАЖИТЕ_ИИН_БИН]
Банк получателя: АО "Halyk Bank" / Kaspi Pay
БИК: HSBKKZKX
IBAN (KZT): KZ000000000000000000
Назначение: Оплата услуг развёртывания AI-шлюза по счёту ${INVOICE_NUM}

Заказчик: Корпоративный клиент (B2B_FINANCE)

ПРЕДМЕТ СЧЁТА:
1. Автономный программный контур AI-обработки клиентских потоков
   и транзакций A18 FinCore ................. 2 500 000.00 KZT

ИТОГО К ОПЛАТЕ: 2 500 000.00 KZT (два миллиона пятьсот тысяч тенге)
НДС не облагается.
Срок действия счета: 3 банковских дня.
============================================================
Статус: Сформирован и верифицирован контуром A18
EOT

echo "[OK] Счёт актуализирован: $FILE"

# Отправка текста инвойса в пульт Telegram
if [ -n "$BOT_TOKEN" ] && [ -n "$CHAT_ID" ]; then
    INVOICE_TEXT=$(cat "$FILE")
    curl -s -F chat_id="$CHAT_ID" \
         -F text="$INVOICE_TEXT" \
         https://api.telegram.org/bot$BOT_TOKEN/sendMessage > /dev/null
    echo "[OK] Счёт отправлен в пульт Telegram."
else
    echo "[!] Переменные BOT_TOKEN / CHAT_ID не найдены, отправка пропущена."
fi
