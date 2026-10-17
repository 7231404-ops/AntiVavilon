#!/data/data/com.termux/files/usr/bin/bash
cd ~/AntiVavilon
pkill -9 -f poller.py 2>/dev/null
pkill -9 -f bot_showcase 2>/dev/null
pkill -9 -f tg_remote_control 2>/dev/null
pkill -9 -f telegram_dispatch 2>/dev/null
sleep 1

if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi

curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/deleteWebhook?drop_pending_updates=true" > /dev/null
nohup python3 tch20_v2/telegram_tch20_v2/poller.py > logs/poller.log 2>&1 &
echo "[+] Citadel A18 Node Kostanay запущен! PID: $! | Инвариант: 0 + 0 = 1"
