#!/data/data/com.termux/files/usr/bin/bash
echo "=========================================="
echo "    СУВЕРЕННЫЙ СРЕЗ УЗЛА [$(date '+%Y-%m-%d %H:%M')]"
echo "=========================================="
echo "[1] СТОРОЖЕВОЙ КОНТУР:"
ps aux | grep watchdog.sh | grep -v grep | awk '{print "    PID: "$2" | Память: "$4" | CPU: "$3"%"}'

echo -e "\n[2] СОСТОЯНИЕ БАЗ ДАННЫХ:"
for db in a18_docflow.db slavic_sovereign.db antivavilon_node.db; do
    if [ -f "$db" ]; then
        SIZE=$(ls -lh "$db" | awk '{print $5}')
        INTEGRITY=$(sqlite3 "$db" "PRAGMA integrity_check;")
        echo "    $db: $SIZE [Целостность: $INTEGRITY]"
    fi
done

echo -e "\n[3] ФИНАНСОВЫЙ БАЛАНС (Вавилон vs Суверенитет):"
sqlite3 a18_docflow.db "SELECT doc_number, counterparty, amount_kzt, status FROM invoices;" | while IFS='|' read -r doc party amt st; do
    echo "    $doc | $party | $amt KZT -> [$st]"
done

echo -e "\n[4] ПОСЛЕДНЯЯ ЗАПИСЬ СТОРОЖА:"
tail -n 2 watchdog.log | sed 's/^/    /'
echo "=========================================="
