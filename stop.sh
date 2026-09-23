#!/data/data/com.termux/files/usr/bin/bash

WORKDIR=$HOME/AntiVavilon
PIDDIR=$WORKDIR/pids

stop_process() {
  local name=$1
  local pidfile=$PIDDIR/$2
  if [ -f "$pidfile" ]; then
    local pid=$(cat "$pidfile")
    if ps -p $pid > /dev/null 2>&1; then
      kill $pid 2>/dev/null
      sleep 1
      if ps -p $pid > /dev/null 2>&1; then
        kill -9 $pid 2>/dev/null
      fi
      echo "🛑 $name (PID: $pid) — STOPPED"
    else
      echo "⚠️ $name (PID: $pid) — already not running"
    fi
    rm -f "$pidfile"
  else
    echo "⚠️ $name — PID file not found"
  fi
}

echo "= STOPPING STACK ="
pkill -f "health_check_loop" 2>/dev/null

stop_process "Core Server" "server_8888.pid"
stop_process "AI Gateway" "gateway.pid"
stop_process "DB Backup" "db_backup.pid"
stop_process "Sales Bot" "sales_bot.pid"
stop_process "Cloudflare Tunnel" "cloudflare.pid"

pkill -9 -f "a18_server_8888.py" 2>/dev/null
pkill -9 -f "ai_gateway.py" 2>/dev/null
pkill -9 -f "db_backup.py" 2>/dev/null
pkill -9 -f "sales_bot.py" 2>/dev/null
pkill -9 -f "cloudflared" 2>/dev/null
