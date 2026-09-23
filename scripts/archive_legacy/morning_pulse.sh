#!/bin/bash
[ -f "$HOME/.env" ] && source "$HOME/.env"

UPTIME=$(uptime -p | sed 's/up //')
FREE_KB=$(df /data | awk 'NR==2 {print $4}')
FREE_GB=$((FREE_KB / 1024 / 1024))
BAT_INFO=$(termux-battery-status 2>/dev/null)
TEMP=$(echo "$BAT_INFO" | jq -r '.temperature')

MSG="🟢 **AntiVavilon Master Node Active**%0A⏱ Uptime: ${UPTIME}%0A🌡 Temp: ${TEMP}°C%0A💾 Free Space: ${FREE_GB}GB"

curl -s "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage?chat_id=${CHAT_ID}&text=${MSG}&parse_mode=Markdown" > /dev/null
