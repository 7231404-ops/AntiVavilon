#!/data/data/com.termux/files/usr/bin/bash
# A18 SELF-HEALING ENGINE
set -e
BASE="$HOME/AntiVavilon"
cd "$BASE"

LAST_GOOD=$(git log --grep="VERIFIED\|CORE\|GUARDIAN" --format="%H" -n 1)
[ -z "$LAST_GOOD" ] && LAST_GOOD=$(git rev-parse HEAD)

git fetch origin main 2>/dev/null || true

if git merge-base --is-ancestor HEAD origin/main 2>/dev/null; then
  echo "[SELF-HEAL] Обнаружено обновление в origin/main. Проверка..."
  git checkout -q origin/main
  
  if bash scripts/check_manifest.sh >/dev/null 2>&1; then
    echo "[✔] Обновление валидно. Фиксация тега..."
    TAG="verified-$(date +%Y%m%d-%H%M)"
    git tag "$TAG"
  else
    echo "[!] Ошибка верификации! Откат на запечатанный коммит: $LAST_GOOD"
    git reset --hard "$LAST_GOOD"
    
    TOKEN=$(grep '^TELEGRAM_BOT_TOKEN=' .control_channel.env | cut -d= -f2- | tr -d '"'\'' ')
    CHAT_ID=$(grep '^CONTROL_CHAT_ID=' .control_channel.env | cut -d= -f2- | tr -d '"'\'' ')
    if [ -n "$TOKEN" ] && [ -n "$CHAT_ID" ]; then
      curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
        -d chat_id="${CHAT_ID}" \
        -d text="🚨 [A18 ALERT] Self-Healing Rollback triggered! Restored to: $LAST_GOOD" >/dev/null
    fi
  fi
fi
