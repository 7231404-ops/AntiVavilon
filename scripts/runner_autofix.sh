#!/bin/bash
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

TARGET_SCRIPT="$1"
LOCK_NAME=$(basename "$TARGET_SCRIPT" .sh)
LOG_ERR="$HOME/AntiVavilon/.locks/${LOCK_NAME}_err.log"

if [ ! -f "$TARGET_SCRIPT" ]; then
  echo "Ошибка: Скрипт $TARGET_SCRIPT не найден!"
  exit 1
fi

# Выполнение под замком с явным перенаправлением stderr
flock -n "$HOME/AntiVavilon/.locks/${LOCK_NAME}.lock" timeout 60s bash "$TARGET_SCRIPT" 2> "$LOG_ERR"
EXIT_CODE=$?

if [ $EXIT_CODE -ne 0 ]; then
  ERR_TEXT=$(cat "$LOG_ERR" 2>/dev/null | head -n 5)
  echo "[AutoFix] Перехвачена ошибка ($EXIT_CODE):${ERR_TEXT}"
  
  if [ -n "$BOT_TOKEN" ] && [ -n "$CHAT_ID" ]; then
    MSG="⚠️ **AutoCoder Alert!**%0AСкрипт \`${LOCK_NAME}\` упал (code $EXIT_CODE):%0A\`\`\`%0A${ERR_TEXT}%0A\`\`\`"
    curl -s "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage?chat_id=${CHAT_ID}&text=${MSG}&parse_mode=Markdown" > /dev/null
  fi
  exit $EXIT_CODE
fi

rm -f "$LOG_ERR" 2>/dev/null
echo "[Runner] Скрипт $LOCK_NAME успешно выполнен."
exit 0
