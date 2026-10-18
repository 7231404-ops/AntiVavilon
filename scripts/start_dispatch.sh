#!/data/data/com.termux/files/usr/bin/bash
cd ~/AntiVavilon
pkill -9 -f telegram_dispatch.py 2>/dev/null
sleep 1
export $(cat .env | xargs)
curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/deleteWebhook?drop_pending_updates=true" > /dev/null
nohup python3 scripts/telegram_dispatch.py > logs/dispatch.log 2>&1 &
echo $! > logs/dispatch.pid
echo "[+] Dispatcher запущен с PID $(cat logs/dispatch.pid)"
sleep 1
tail -n 20 logs/dispatch.log
