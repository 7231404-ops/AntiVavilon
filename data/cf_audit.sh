#!/bin/bash
echo "=== [A18 OS] CLOUDFLARE INFRASTRUCTURE AUDIT ==="
echo "📅 Date: $(date)"
echo ""

echo "1. 🔑 Сертификаты авторизации (~/.cloudflared):"
if [ -f ~/.cloudflared/cert.pem ]; then
    echo "  [OK] cert.pem найден. Размер: $(stat -c%s ~/.cloudflared/cert.pem) bytes"
else
    echo "  [FAIL] cert.pem отсутствует!"
fi

echo ""
echo "2. 📁 Локальные файлы конфигурации и ключей:"
ls -la ~/.cloudflared/ 2>/dev/null

echo ""
echo "3. 🌐 Список существующих именованных туннелей (Active Cloudflare Tunnels):"
cloudflared tunnel list 2>&1

echo ""
echo "4. 🛠 Статус локального HTTP-сервера (8080):"
if pgrep -f "web3d_server" > /dev/null; then
    echo "  [OK] web3d_server запущен (PID: $(pgrep -f web3d_server))"
    curl -sI http://localhost:8080 | head -n 3
else
    echo "  [FAIL] web3d_server на порту 8080 НЕ запущен!"
fi

echo ""
echo "5. 🔄 Текущие запущенные процессы cloudflared:"
ps aux | grep cloudflared | grep -v grep

echo "==============================================="
