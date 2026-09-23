#!/data/data/com.termux/files/usr/bin/bash
cd ~/AntiVavilon
pkill -f a18_public_hub; pkill -f cloudflared
mkdir -p logs
nohup python3 -u a18_public_hub.py > logs/public_hub.log 2>&1 &
sleep 2
nohup cloudflared tunnel --config ~/.cloudflared/config-prod.yml run > logs/cf_tunnel.log 2>&1 &
nohup cloudflared tunnel --url http://127.0.0.1:8888 > logs/quick.log 2>&1 &
sleep 3
curl -s http://127.0.0.1:8888/api/status
echo ""
curl -s https://api.a18.systems/v1/models
nohup python3 -u ~/AntiVavilon/a18_sales_bot.py > ~/AntiVavilon/logs/bot.log 2>&1 &
