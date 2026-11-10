#!/data/data/com.termux/files/usr/bin/bash
set -e

DIR="$HOME/AntiVavilon"
NEW_DATE=$(date +%Y%m%d)
NEW_LEDGER="$DIR/ledger_${NEW_DATE}.json"

if [ ! -f "$NEW_LEDGER" ]; then
    cat << EOT > "$NEW_LEDGER"
{
  "date": "$(date '+%d.%m.%Y')",
  "total_revenue": 0.0,
  "total_margin": 0.0,
  "transactions_count": 0,
  "transactions": []
}
EOT
    echo "[OK] Открыт новый суверенный реестр: ledger_${NEW_DATE}.json"
else
    echo "[!] Реестр ledger_${NEW_DATE}.json уже существует."
fi
