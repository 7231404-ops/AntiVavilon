#!/data/data/com.termux/files/usr/bin/bash
source ~/.a18_env 2>/dev/null
pkill -9 -f ai_gateway.py; pkill -9 -f a18_public_hub.py; pkill -9 -f a18_sales_bot.py
sleep 1
mkdir -p ~/AntiVavilon/logs
nohup python3 -u ~/AntiVavilon/ai_gateway.py > ~/AntiVavilon/logs/gateway.log 2>&1 &
nohup python3 -u ~/AntiVavilon/a18_public_hub.py > ~/AntiVavilon/logs/public_hub.log 2>&1 &
nohup python3 -u ~/AntiVavilon/a18_sales_bot.py > ~/AntiVavilon/logs/bot.log 2>&1 &
sleep 2
echo "=== GATEWAY 9005 v6 ==="; curl -s http://127.0.0.1:9005/api/status
echo ""
echo "=== HUB 8888 v6 ==="; curl -s http://127.0.0.1:8888/api/status | head -c 400
echo ""
ps aux | grep -E "ai_gateway|public_hub|sales_bot" | grep -v grep
