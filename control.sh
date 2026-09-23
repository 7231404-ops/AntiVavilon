#!/bin/bash
echo "=== ПУЛЬТ КОНТРОЛЯ A18 EDGE GATEWAY ==="
echo "Время: $(date '+%Y-%m-%d %H:%M:%S')"
echo "----------------------------------------"

PAGES=(
  "https://antivavilon-sap.surge.sh/"
  "https://antivavilon-sap.surge.sh/pay/INV-SAP-2609211953.html"
  "https://antivavilon-sap.surge.sh/executive_summary.html"
  "https://antivavilon-sap.surge.sh/proposal_logistics.html"
  "https://antivavilon-sap.surge.sh/proposal_energy.html"
  "https://antivavilon-sap.surge.sh/03_news_kostanay_ru.mp3"
)

for url in "${PAGES[@]}"; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$url")
  if [ "$STATUS" -eq 200 ]; then
    echo "[OK: $STATUS] $url"
  else
    echo "[ERR: $STATUS] $url"
  fi
done

echo "----------------------------------------"
echo "Канал Kaspi Gold: +7 778 560 41 42"
echo "========================================"
