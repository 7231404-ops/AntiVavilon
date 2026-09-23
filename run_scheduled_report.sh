#!/data/data/com.termux/files/usr/bin/bash
source ~/.bashrc
export TELEGRAM_BOT_TOKEN="$A18_BOT_TOKEN"
export TELEGRAM_CHAT_ID="$TELEGRAM_ADMIN_ID"

/data/data/com.termux/files/usr/bin/python ~/AntiVavilon/a18_telegram_dispatcher.py report >> ~/AntiVavilon/dispatcher_cron.log 2>&1
