#!/data/data/com.termux/files/usr/bin/bash
set -e

LEDGER_FILE="$HOME/AntiVavilon/ledger_$(date +%Y%m%d).json"

cat << 'EOT' > "$LEDGER_FILE"
{
  "date": "2026-11-03",
  "gateway": "A18_FinCore",
  "currency": "KZT",
  "total_revenue": 5000000.00,
  "total_margin": 250000.00,
  "transactions": [
    {
      "invoice": "A18-20261103-01",
      "client": "B2B_FINANCE #1",
      "amount": 2500000.00,
      "margin": 125000.00,
      "timestamp": "03.11.2026 12:49:28",
      "status": "PAID"
    },
    {
      "invoice": "A18-20261103-02",
      "client": "B2B_FINANCE #2",
      "amount": 2500000.00,
      "margin": 125000.00,
      "timestamp": "03.11.2026 12:51:30",
      "status": "PAID"
    }
  ]
}
EOT

echo "[OK] Реестр транзакций обновлен: $LEDGER_FILE"
cat "$LEDGER_FILE"
