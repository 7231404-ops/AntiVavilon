#!/data/data/com.termux/files/usr/bin/bash
cd ~/AntiVavilon

echo "[*] 1. Удержание питания (Wake-lock)..."
termux-wake-lock

echo "[*] 2. Очистка старых процессов..."
pkill -9 -f "a18-monolith" 2>/dev/null
pkill -f "openai_gateway.py" 2>/dev/null
pkill -f "http.server 5174" 2>/dev/null
pkill -f "a18_telegram_bot.py" 2>/dev/null
pkill -f "auto_reporter.py" 2>/dev/null
pkill -9 -f "v1_proxy.py" 2>/dev/null
pkill -9 -f "dash_auth_proxy.py" 2>/dev/null
pkill -9 -f "sheriff_controller.py" 2>/dev/null
pkill -f "cloudflared" 2>/dev/null
sleep 2

mkdir -p logs

echo "[*] 3. Старт API Gateway (9007)..."
nohup python3 -u scripts/openai_gateway.py > logs/gateway_openai.log 2>&1 &
sleep 2

echo "[*] 4. Старт Web Dashboard (5174)..."
nohup python3 -m http.server 5174 --directory ~/AntiVavilon/public > logs/webapp_public.log 2>&1 &
sleep 2

echo "[*] 5. Старт Cloudflare Tunnel..."
nohup cloudflared tunnel run > logs/tunnel.log 2>&1 &
sleep 3

echo "[*] 6. Старт Диспетчера отчетов (3x в день)..."
nohup python3 -u scripts/auto_reporter.py > logs/reporter.log 2>&1 &
sleep 1

echo "[*] 7. Старт Telegram-бота..."
if [ -f "a18_telegram_bot.py" ]; then
    nohup python3 -u a18_telegram_bot.py > logs/bot.log 2>&1 &
fi
sleep 2

echo "=========================================="
echo "          A18 NODE: СТАТУС СЛУЖБ          "
echo "=========================================="
echo -n "API Gateway (9007)  : "
curl -s http://127.0.0.1:9007/ || echo "OFFLINE"
echo ""
echo -n "Web Dashboard (5174): "
curl -s -I http://127.0.0.1:5174 | head -n 1
echo "=========================================="
echo "Активные процессы узла:"
pgrep -fl "python3|cloudflared"
