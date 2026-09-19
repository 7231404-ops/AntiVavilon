#!/bin/bash
JSON_FILE="${1:-~/AntiVavilon/gold_evidence.json}"
DB_FILE="$HOME/AntiVavilon/a18_ledger.db"

if [ ! -f "$JSON_FILE" ]; then
    echo "Ошибка: Файл $JSON_FILE не найден."
    exit 1
fi

# Извлечение полей через jq
E_ID=$(jq -r '.event_id' "$JSON_FILE")
T_TYPE=$(jq -r '.transaction_type' "$JSON_FILE")
PROV=$(jq -r '.provider' "$JSON_FILE")
P_TX_ID=$(jq -r '.provider_tx_id' "$JSON_FILE")
AMT=$(jq -r '.amount' "$JSON_FILE")
CUR=$(jq -r '.currency' "$JSON_FILE")
RCPT=$(jq -r '.recipient' "$JSON_FILE")
WV=$(jq -r 'if .webhook_verified then 1 else 0 end' "$JSON_FILE")
IP=$(jq -r 'if .idempotency_passed then 1 else 0 end' "$JSON_FILE")
LR=$(jq -r 'if .ledger_recorded then 1 else 0 end' "$JSON_FILE")
REC=$(jq -r 'if .reconciled then 1 else 0 end' "$JSON_FILE")
STATUS=$(jq -r '.evidence_status' "$JSON_FILE")
TS=$(jq -r '.timestamp' "$JSON_FILE")
HASH=$(jq -r '.merkle_hash' "$JSON_FILE")

sqlite3 "$DB_FILE" "INSERT OR REPLACE INTO payment_evidence VALUES (
  '$E_ID', '$T_TYPE', '$PROV', '$P_TX_ID', 
  $AMT, '$CUR', '$RCPT', $WV, $IP, $LR, $REC, '$STATUS', 
  '$TS', '$HASH'
);"

echo "Запись $E_ID со статусом $STATUS успешно внесена в реестр."
