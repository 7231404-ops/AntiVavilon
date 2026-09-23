#!/bin/bash
set -euo pipefail

DB="$HOME/AntiVavilon/a18_ledger.db"

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║             ANTIVAVILON NODE HEALTH & AUDIT                  ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo
echo "┌─ [1] БАЗА ЗНАНИЙ (FSM State Distribution)"
for st in RECORDED VERIFIED LEARNED; do
    cnt=$(sqlite3 "$DB" "SELECT count(*) FROM self_learning_memory WHERE status='$st';" 2>/dev/null || echo 0)
    printf "│  • %-10s :  %s\n" "$st" "$cnt"
done
echo "│"

echo "├─ [2] ЦЕЛОСТНОСТЬ ДОКАЗАТЕЛЬСТВ (Hash-Chain)"
python3 "$HOME/AntiVavilon/scripts/verify_chain.py" 2>&1 | sed 's/^/│  /'
echo "│"

echo "├─ [3] ПОСЛЕДНИЕ СОБЫТИЯ АУДИТА"
sqlite3 -separator $'\t' "$DB" "
SELECT
    event_type,
    COALESCE(target_id, '-'),
    COALESCE(old_value, '-') || ' → ' || COALESCE(new_value, '-'),
    substr(COALESCE(comment, ''), 1, 35)
FROM audit_log
ORDER BY id DESC
LIMIT 4;
" | while IFS=$'\t' read -r etype tid transition comment; do
    printf "│  • %-11s | ID %-3s | %-18s | %s\n" "$etype" "$tid" "$transition" "$comment"
done
echo "│"

echo "├─ [4] ФИНАНСОВЫЙ СУВЕРЕНИТЕТ"
ORDERS_SUM=$(sqlite3 "$DB" "SELECT COALESCE(SUM(amount), 0) FROM orders;" 2>/dev/null || echo 0)
RESERVE_SUM=$(sqlite3 "$DB" "SELECT COALESCE(total_reserve, 0.0) FROM reserve_fund ORDER BY id DESC LIMIT 1;" 2>/dev/null || echo 0)
printf "│  • Оборот заказов  : %s KZT\n" "$ORDERS_SUM"
printf "│  • Резервный фонд  : %s KZT\n" "$RESERVE_SUM"
echo "└──────────────────────────────────────────────────────────────"
