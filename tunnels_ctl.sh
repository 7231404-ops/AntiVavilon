#!/bin/sh
BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
LOG_DIR="$BASE_DIR/logs"
CF_BIN="/data/data/com.termux/files/usr/bin/cloudflared"

mkdir -p "$LOG_DIR"

case "$1" in
    start)
        echo "Запуск туннелей Cloudflare..."
        # 1. Туннель для 8080 (WebApp)
        nohup "$CF_BIN" tunnel --url http://127.0.0.1:8080 --no-autoupdate > "$LOG_DIR/cf_tunnel.log" 2>&1 &
        # 2. Туннель для 1517 (Utopia)
        nohup "$CF_BIN" tunnel --url http://127.0.0.1:1517 --no-autoupdate > "$LOG_DIR/cf_tunnel_1517.log" 2>&1 &
        ;;
    stop)
        echo "Остановка туннелей..."
        pkill -f "cloudflared tunnel --url" 2>/dev/null
        ;;
    restart)
        "$0" stop
        sleep 2
        "$0" start
        ;;
    *)
        echo "Использование: $0 {start|stop|restart}"
        exit 1
        ;;
esac
