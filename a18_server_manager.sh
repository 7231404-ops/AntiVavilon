#!/data/data/com.termux/files/usr/bin/bash
cd /data/data/com.termux/files/home/AntiVavilon

case "$1" in
    status)
        echo "======================================================="
        echo "📊 A18 SYSTEMS — СТАТУС СЕРВЕРОВ (S905 КОСТАНАЙ / ТОБЫЛ)"
        echo "======================================================="
        echo "• 🔑 SSH Server (порт 8022):       $(pgrep -f sshd >/dev/null && echo '🟢 ACTIVE' || echo '🔴 STOPPED')"
        echo "• 📻 Web & Radio Server (8888):     $(pgrep -f a18_server_8888 >/dev/null && echo '🟢 ACTIVE' || echo '🔴 STOPPED')"
        echo "• 🏛 RAG Radar & Ядро A18:         $(pgrep -f run_a18 >/dev/null && echo '🟢 ACTIVE' || echo '🔴 STOPPED')"
        echo "• 🌐 Cloudflare HTTPS Tunnel:      $(pgrep -f cloudflared >/dev/null && echo '🟢 ACTIVE' || echo '🔴 STOPPED')"
        echo "• ⏰ Cron Scheduler (Бэкапы/Время): $(pgrep -f crond >/dev/null && echo '🟢 ACTIVE' || echo '🔴 STOPPED')"
        echo "• 🛡 Фоновый сторож (Watchdog):     $(pgrep -f watchdog_a18 >/dev/null && echo '🟢 ACTIVE' || echo '🔴 STOPPED')"
        echo "======================================================="
        TUNNEL_URL=$(grep -o 'https://[a-zA-Z0-9-]*\.trycloudflare\.com' data/cloudflared.log 2>/dev/null | tail -n 1)
        if [ -n "$TUNNEL_URL" ]; then
            echo "🌐 Публичный адрес: $TUNNEL_URL"
        fi
        IP=$(ip -4 addr show 2>/dev/null | grep -oP '(?<=inet\s)\d+(\.\d+){3}' | grep -v '127.0.0.1' | head -n 1)
        echo "🏠 Локальный адрес: http://${IP:-192.168.31.52}:8888"
        echo "======================================================="
        ;;
    start)
        termux-wake-lock
        sshd 2>/dev/null || true
        crond 2>/dev/null || true
        
        # 1. Запуск ядра и оракула
        if ! pgrep -f "run_a18_live" >/dev/null; then
            nohup python3 run_a18_live.py > logs/a18_daemon.log 2>&1 &
        fi
        # 2. Запуск медиа-сервера
        if ! pgrep -f "a18_server_8888" >/dev/null; then
            nohup python3 a18_server_8888.py > logs/server_8888.log 2>&1 &
        fi
        # 3. Запуск сторожа
        if ! pgrep -f "watchdog_a18" >/dev/null; then
            nohup ./watchdog_a18.sh > logs/watchdog.log 2>&1 &
        fi
        # 4. Запуск туннеля
        if ! pgrep -f "cloudflared" >/dev/null; then
            nohup cloudflared tunnel --url http://127.0.0.1:8888 > data/cloudflared.log 2>&1 &
        fi
        echo "🚀 Все сервера A18 Systems запущены в фоне!"
        sleep 2
        $0 status
        ;;
    stop)
        pkill -9 -f "run_a18" 2>/dev/null || true
        pkill -9 -f "a18_server" 2>/dev/null || true
        pkill -9 -f "watchdog_a18" 2>/dev/null || true
        pkill -9 -f "cloudflared" 2>/dev/null || true
        echo "🛑 Все серверные службы остановлены."
        ;;
    restart)
        $0 stop
        sleep 2
        $0 start
        ;;
    *)
        echo "Использование: ./a18_server_manager.sh {status|start|stop|restart}"
        ;;
esac
