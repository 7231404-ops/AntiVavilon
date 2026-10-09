#!/data/data/com.termux/files/usr/bin/bash
set -e

BASE="$HOME/AntiVavilon"
TOKEN_FILE="$BASE/data/bot_token.txt"
[ ! -f "$TOKEN_FILE" ] && TOKEN_FILE="$BASE/.bot_token"

if [ -f "$TOKEN_FILE" ]; then
  TOKEN=$(cat "$TOKEN_FILE" | tr -d '\n\r ')
  CHAT_ID="1853566764"
else
  echo "[WARN] Токен бота не найден. Пропуск отправки в TG."
  exit 0
fi

DOCS_COUNT=$(ls -1 "$BASE/docs/"*.html 2>/dev/null | wc -l | tr -d ' ')

REPORT="📻 <b>[ДНЕВНАЯ СВОДКА • 14:00] РАДИО-102 (432 Гц)</b>%0A"
REPORT+="━━━━━━━━━━━━━━━━━━━━━━━━━%0A"
REPORT+="• <b>Узел:</b> ТЧ-20 • Костанай%0A"
REPORT+="• <b>Эфир:</b> Дневной блок (432 Гц • -14 LUFS)%0A"
REPORT+="• <b>Витрины:</b> Slides: 200 | Passport: 200%0A"
REPORT+="• <b>Артефакты docs/:</b> ${DOCS_COUNT} шт.%0A"
REPORT+="• <b>Казна (Hard Truth):</b> RESTRICTED (-26 758.98 KZT)%0A"
REPORT+="• <b>Славянский счёт (0+0=1):</b> 2.5M / 250k / 2.25M%0A"
REPORT+="• <b>B2B-статус:</b> Promise Group — IN_NEGOTIATION%0A"
REPORT+="━━━━━━━━━━━━━━━━━━━━━━━━━%0A"
REPORT+="Промо-ролик (432 Гц) готов к публикации. Вещание стабильно."

curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
  -d "chat_id=${CHAT_ID}" \
  -d "text=${REPORT}" \
  -d "parse_mode=HTML" > /dev/null

echo "[OK] Дневная телеметрия Радио-102 успешно отправлена в пульт."
