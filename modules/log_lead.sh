#!/usr/bin/env bash
clear
echo "======================================================="
echo "        A18 LEAD TRACKER :: ФИКСАЦИЯ СДЕЛКИ            "
echo "======================================================="
echo ""

DATA_DIR="$HOME/AntiVavilon/data"
LEADS_FILE="$DATA_DIR/leads.csv"
mkdir -p "$DATA_DIR"

if [ ! -f "$LEADS_FILE" ]; then
    echo "timestamp,company,phone,product,amount_kzt,status" > "$LEADS_FILE"
fi

read -r -p "1. Компания / ЛПР: " COMPANY
read -r -p "2. Телефон / WhatsApp: " PHONE
read -r -p "3. Продукт [A18 Telemetry & Voice]: " PRODUCT
PRODUCT=${PRODUCT:-"A18 Telemetry & Voice"}
read -r -p "4. Сумма сделки [102400]: " AMOUNT
AMOUNT=${AMOUNT:-"102400"}
read -r -p "5. Статус [Оффер отправлен]: " STATUS
STATUS=${STATUS:-"Оффер отправлен"}

TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")

echo "$TIMESTAMP,\"$COMPANY\",\"$PHONE\",\"$PRODUCT\",$AMOUNT,\"$STATUS\"" >> "$LEADS_FILE"

echo ""
echo "--- СДЕЛКА УСПЕШНО ЗАРЕГИСТРИРОВАНА ---"
tail -n 1 "$LEADS_FILE"
echo ""
echo "======================================================="
read -n 1 -s -r -p "Нажмите любую клавишу для возврата в меню..."
