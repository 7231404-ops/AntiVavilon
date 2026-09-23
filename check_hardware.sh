#!/bin/bash
[ -f "$HOME/.env" ] && source "$HOME/.env"

# Ротация: удаляем логи и старые временные файлы старше 7 дней
find $HOME/AntiVavilon/backups -name "*.log" -mtime +7 -delete 2>/dev/null
find /tmp -type f -mtime +3 -delete 2>/dev/null

# 1. Проверка свободного места (порог: 1000 MB)
FREE_KB=$(df /data | awk 'NR==2 {print $4}')
FREE_MB=$((FREE_KB / 1024))

if [ "$FREE_MB" -lt 1000 ]; then
  MSG="⚠️ **AntiVavilon HW Alert!**%0AКритически мало памяти: ${FREE_MB}MB. Тяжелые задачи отложены."
  curl -s "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage?chat_id=${CHAT_ID}&text=${MSG}&parse_mode=Markdown" > /dev/null
  exit 1
fi

# 2. Проверка батареи и температуры
BAT_INFO=$(termux-battery-status 2>/dev/null)

if [ -n "$BAT_INFO" ]; then
  PERCENT=$(echo "$BAT_INFO" | jq -r '.percentage')
  TEMP=$(echo "$BAT_INFO" | jq -r '.temperature')
  TEMP_INT=${TEMP%.*}

  if [ "$PERCENT" -lt 20 ]; then
    MSG="⚠️ **AntiVavilon HW Alert!**%0AНизкий заряд батареи: ${PERCENT}%. Тяжелые задачи отложены."
    curl -s "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage?chat_id=${CHAT_ID}&text=${MSG}&parse_mode=Markdown" > /dev/null
    exit 1
  fi

  if [ "$TEMP_INT" -gt 42 ]; then
    MSG="🔥 **AntiVavilon HW Alert!**%0AПерегрев устройства: ${TEMP}°C. Тяжелые задачи отложены."
    curl -s "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage?chat_id=${CHAT_ID}&text=${MSG}&parse_mode=Markdown" > /dev/null
    exit 1
  fi
fi

exit 0
