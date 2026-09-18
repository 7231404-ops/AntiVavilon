#!/data/data/com.termux/files/usr/bin/bash
LOG="$HOME/AntiVavilon/logs/remote_bot.log"
if [ -f "$LOG" ] && [ $(stat -c%s "$LOG") -gt 5242880 ]; then
  mv "$LOG" "${LOG}.1"
  touch "$LOG"
fi
