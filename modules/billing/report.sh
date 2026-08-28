#!/data/data/com.termux/files/usr/bin/bash
DB="/data/data/com.termux/files/home/billing.db"

echo "=== 📊 ОТЧЕТ ПО БИЛЛИНГУ ($(date '+%Y-%m-%d %H:%M:%S')) ==="
sqlite3 "$DB" -box "
  SELECT 
    COUNT(*) AS total_tx,
    ROUND(SUM(CAST(charged AS NUMERIC)), 2) AS total_revenue_usd,
    ROUND(AVG(execution_time_ms), 3) AS avg_latency_ms
  FROM audit_ledger;
"
echo ""
echo "=== 👥 ТЕКУЩИЕ БАЛАНСЫ ==="
sqlite3 "$DB" -box "SELECT user_id, balance, currency FROM accounts;"
