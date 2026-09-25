#!/data/data/com.termux/files/usr/bin/bash
DOC_NUM="$1"
AMOUNT="$2"
TX_ID="${3:-TX-SH-MANUAL}"

if [ -z "$DOC_NUM" ]; then
    echo "[-] Укажите номер инвойса: ./confirm_pay.sh <INV-XXXX> [AMOUNT] [TX_ID]"
    exit 1
fi

if [ -z "$AMOUNT" ]; then
    # Если сумма не задана явно — подтягиваем из базы для валидации
    AMOUNT=$(sqlite3 a18_docflow.db "SELECT amount_kzt FROM invoices WHERE doc_number = '$DOC_NUM';")
fi

python3 confirm_pay.py "$DOC_NUM" "$AMOUNT" "$TX_ID" "BASH_GATE"
