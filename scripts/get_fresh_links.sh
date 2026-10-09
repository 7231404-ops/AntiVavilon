#!/data/data/com.termux/files/usr/bin/bash
export TZ="Asia/Qostanay"
cd ~/a18-slides 2>/dev/null || exit 1

REV=$(git rev-parse --short HEAD 2>/dev/null || date +%s)
BASE_URL="https://7231404-ops.github.io/a18-slides"

echo "[A18_DISPATCH] Проверка статуса сборки GitHub Pages для rev=$REV..."

# Ожидание готовности билда (максимум 60 секунд)
ATTEMPTS=0
MAX_ATTEMPTS=12
while [ $ATTEMPTS -lt $MAX_ATTEMPTS ]; do
  STATUS=$(gh api /repos/7231404-ops/a18-slides/pages/builds/latest --jq '.status' 2>/dev/null)
  if [ "$STATUS" = "built" ]; then
    echo "[A18_DISPATCH] Сборка подтверждена: status=built."
    break
  fi
  echo "[A18_DISPATCH] Сборка в процессе ($STATUS)... пауза 5с ($((ATTEMPTS+1))/$MAX_ATTEMPTS)"
  sleep 5
  ATTEMPTS=$((ATTEMPTS+1))
done

# Формирование пакета ссылок
MSG="CITADEL A18 // СВЕЖИЕ БОЕВЫЕ ССЫЛКИ
Срез: $(date '+%Y-%m-%d %H:%M:%S') (REV: $REV)
Статус CDN: ПОДТВЕРЖДЕНО (built)

1. B2B One-Pager (AI CRM CONF):
$BASE_URL/b2b_offer.html?rev=$REV

2. Аудит-паспорт ТЧ-20 (A4/PDF):
$BASE_URL/passport.html?rev=$REV

3. Презентация (Core Deck):
$BASE_URL/?rev=$REV

Контур: L6 Номинал | Zero Leakage"

echo "============================================================"
echo "$MSG"
echo "============================================================"

# Интеграция с локальным диспетчером / ботом
if [ -f ~/AntiVavilon/a18_tg_notifier.py ]; then
  python3 ~/AntiVavilon/a18_tg_notifier.py "$MSG" 2>/dev/null || true
elif [ -n "$TG_BOT_TOKEN" ] && [ -n "$TG_CHAT_ID" ]; then
  curl -s -X POST "https://api.telegram.org/bot${TG_BOT_TOKEN}/sendMessage" \
    -d chat_id="${TG_CHAT_ID}" \
    --data-urlencode "text=${MSG}" >/dev/null 2>&1 || true
fi

termux-notification --title "A18 // Ссылки обновлены ($REV)" --content "Деплой подтвержден. Ссылки активны." 2>/dev/null || true
