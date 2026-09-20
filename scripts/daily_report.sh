#!/bin/bash
BOT_TOKEN="REDACTED_TG_TOKEN"
CHAT_ID="1853566764"
LEDGER_FILE="/data/data/com.termux/files/home/AntiVavilon/LEDGER_SNAPSHOT.md"

GW=$(curl -s --max-time 2 http://127.0.0.1:9007/ >/dev/null && echo "ONLINE" || echo "DOWN")
WEB=$(curl -s --max-time 2 http://127.0.0.1:5174/ >/dev/null && echo "ONLINE" || echo "DOWN")
CF=$(pgrep -f cloudflared >/dev/null && echo "ONLINE" || echo "OFFLINE")
WATCHER=$(pgrep -f tron_watcher.py >/dev/null && echo "ONLINE" || echo "OFFLINE")

ORDERS=$(grep -c "ORD-" "$LEDGER_FILE" 2>/dev/null || echo "0")
BAL=$((ORDERS * 5000))
TIME_NOW=$(date "+%Y-%m-%d %H:%M:%S")

MSG="📊 <b>[РЕГУЛЯРНЫЙ ОТЧЁТ КАЗНЫ A18]</b>%0A"
MSG+="⏰ <i>${TIME_NOW}</i>%0A%0A"
MSG+="💰 <b>Баланс:</b> ${BAL} KZT%0A"
MSG+="📦 <b>Заказов:</b> ${ORDERS}%0A"
MSG+="👤 <b>Лидов:</b> 1%0A%0A"
MSG+="🛰 <b>Статус узлов:</b>%0A"
MSG+="• Шлюз :9007 ➔ <b>${GW}</b>%0A"
MSG+="• Витрина :5174 ➔ <b>${WEB}</b>%0A"
MSG+="• TRON Watcher ➔ <b>${WATCHER}</b>%0A"
MSG+="• Туннель Cloudflare ➔ <b>${CF}</b>%0A"
MSG+="📍 <i>Kostanay TCH-20</i>"

curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
  -d "chat_id=${CHAT_ID}" \
  -d "text=${MSG}" \
  -d "parse_mode=HTML" >/dev/null
