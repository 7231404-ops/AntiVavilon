#!/data/data/com.termux/files/usr/bin/bash

TUNNEL_ID=811ee890-302a-4a47-8e77-30fbd3ed88da
WORKDIR=$HOME/AntiVavilon
LOGDIR=$WORKDIR/logs
PIDDIR=$WORKDIR/pids
DATE=$(date +"%Y-%m-%d_%H-%M-%S")
HEALTH_INTERVAL=60

mkdir -p "$LOGDIR" "$PIDDIR"
cd "$WORKDIR"

# Подгрузка конфигурации окружения
[ -f "$WORKDIR/.env" ] && export $(grep -v '^#' "$WORKDIR/.env" | xargs)

echo "= Killing old stack ="
pkill -9 -f cloudflared 2>/dev/null
pkill -9 -f a18_server_8888.py 2>/dev/null
pkill -9 -f ai_gateway.py 2>/dev/null
pkill -9 -f sales_bot.py 2>/dev/null
pkill -9 -f db_backup.py 2>/dev/null
sleep 1

for cmd in python3 cloudflared curl; do
  if ! command -v $cmd >/dev/null 2>&1; then
    echo "❌ Missing dependency: $cmd"
    exit 1
  fi
done

send_notify() {
  local title=$1
  local msg=$2
  local color=$3
  if command -v termux-notification >/dev/null 2>&1; then
    termux-notification --title "$title" --content "$msg" --priority high --sound --color "$color"
  fi
}

run_with_restart() {
  local name=$1
  local color=$2
  shift 2
  send_notify "AntiVavilon Info" "▶ $name started successfully" "$color"
  while true; do
    echo "▶ Starting $name..."
    "$@" >> "$LOGDIR/${name}_${DATE}.log" 2>&1
    echo "❌ $name crashed, restarting in 5s..."
    send_notify "AntiVavilon ALERT" "❌ $name CRASHED! Restarting..." "#FF0000"
    sleep 5
  done
}

cleanup_logs() {
  local name=$1
  ls -1t "$LOGDIR/${name}_"*.log 2>/dev/null | tail -n +11 | xargs -r rm -f
}

export -f send_notify
export -f run_with_restart
export LOGDIR DATE

echo "= Starting A18 Core Stack ="

# 1. Core Web Server
cleanup_logs "server_8888"
nohup bash -c "run_with_restart server_8888 '#00FF00' python3 -u a18_server_8888.py" >/dev/null 2>&1 &
SERVER_PID=$!
echo $SERVER_PID > "$PIDDIR/server_8888.pid"

# 2. AI Gateway
cleanup_logs "gateway"
nohup bash -c "run_with_restart gateway '#FFD700' python3 -u ai_gateway.py" >/dev/null 2>&1 &
GATEWAY_PID=$!
echo $GATEWAY_PID > "$PIDDIR/gateway.pid"

# 3. DB Backup Daemon
if [ -f "$WORKDIR/modules/db_backup.py" ] && [ -n "$SALES_BOT_TOKEN" ] && [ "$SALES_BOT_TOKEN" != "1234567890:ABC-DEF_your_bot_token" ]; then
  cleanup_logs "db_backup"
  nohup bash -c "run_with_restart db_backup '#1E90FF' python3 -u modules/db_backup.py" >/dev/null 2>&1 &
  BACKUP_PID=$!
  echo $BACKUP_PID > "$PIDDIR/db_backup.pid"
fi

# 4. Sales & Billing Bot
if [ -f "$WORKDIR/modules/sales_bot.py" ] && [ -n "$SALES_BOT_TOKEN" ] && [ "$SALES_BOT_TOKEN" != "1234567890:ABC-DEF_your_bot_token" ]; then
  cleanup_logs "sales_bot"
  nohup bash -c "run_with_restart sales_bot '#9370DB' python3 -u modules/sales_bot.py" >/dev/null 2>&1 &
  SALES_PID=$!
  echo $SALES_PID > "$PIDDIR/sales_bot.pid"
fi

sleep 3

# 5. Cloudflare Argo Tunnel
echo "= Starting Permanent Tunnel a18-core ($TUNNEL_ID) ="
cleanup_logs "cloudflare"
nohup bash -c "run_with_restart cloudflare '#00FFFF' cloudflared tunnel run a18-core" >/dev/null 2>&1 &
CLOUDFLARE_PID=$!
echo $CLOUDFLARE_PID > "$PIDDIR/cloudflare.pid"

sleep 5

echo ""
echo "= PID MONITOR ="
[ -f "$PIDDIR/server_8888.pid" ] && echo "  Core Server PID: $(cat "$PIDDIR/server_8888.pid")"
[ -f "$PIDDIR/gateway.pid" ]     && echo "  AI Gateway  PID: $(cat "$PIDDIR/gateway.pid")"
[ -f "$PIDDIR/db_backup.pid" ]   && echo "  DB Backup   PID: $(cat "$PIDDIR/db_backup.pid")"
[ -f "$PIDDIR/sales_bot.pid" ]   && echo "  Sales Bot   PID: $(cat "$PIDDIR/sales_bot.pid")"
[ -f "$PIDDIR/cloudflare.pid" ]  && echo "  Cloudflare  PID: $(cat "$PIDDIR/cloudflare.pid")"

# 6. Фоновый Health-Check
pkill -f "health_check_loop" 2>/dev/null || true
(
  exec -a "health_check_loop" bash -c "
  while true; do
    if ! curl -s http://127.0.0.1:9005/v1/models -H 'Authorization: Bearer promo_f1f69d' | grep -q 'object'; then
      send_notify 'AntiVavilon ALERT' '❌ Health-check failed! API not responding' '#FF4500'
    fi
    sleep $HEALTH_INTERVAL
  done"
) &

echo ""
echo "= LOCAL CHECK ="
curl -s http://127.0.0.1:8888/status | head -n 2
echo ""
curl -s http://127.0.0.1:9005/v1/models -H "Authorization: Bearer promo_f1f69d"

echo ""
echo "= PUBLIC PERMANENT CHECK ="
curl -s https://a18.a18.systems/status | head -n 2
echo ""
curl -s https://api.a18.systems/v1/models -H "Authorization: Bearer promo_f1f69d"

echo ""
echo "╔════════════════════════════════════╗"
echo "║  ✅ PERMANENT STACK LIVE           ║"
echo "║  🌐 https://a18.a18.systems        ║"
echo "║  ⚡ https://api.a18.systems/v1     ║"
echo "╚════════════════════════════════════╝"
