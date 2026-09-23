#!/data/data/com.termux/files/usr/bin/bash
cd ~/AntiVavilon
mkdir -p logs pids

echo "[$(date)] Starting Mesh Core..."

# Gateway
if ! pgrep -f "gateway.py" > /dev/null; then
  if [ -f "modules/gateway.py" ]; then
    nohup python3 -u modules/gateway.py > logs/gateway.log 2>&1 &
  elif [ -f "gateway.py" ]; then
    nohup python3 -u gateway.py > logs/gateway.log 2>&1 &
  fi
  echo $! > pids/gateway.pid
  echo "  + gateway started"
fi

# Learning Loop
if ! pgrep -f "a18_learning_loop_v2.py" > /dev/null; then
  if [ -f "a18_learning_loop_v2.py" ]; then
    nohup python3 -u a18_learning_loop_v2.py --loop 300 > logs/learning_loop.log 2>&1 &
    echo $! > pids/learning_loop.pid
    echo "  + learning_loop started"
  fi
fi

# Watchdog
if ! pgrep -f "watchdog_v2.py" > /dev/null; then
  if [ -f "modules/watchdog_v2.py" ]; then
    nohup python3 -u modules/watchdog_v2.py > logs/watchdog.log 2>&1 &
  elif [ -f "watchdog_v2.py" ]; then
    nohup python3 -u watchdog_v2.py > logs/watchdog.log 2>&1 &
  fi
  echo $! > pids/watchdog.pid
  echo "  + watchdog started"
fi

echo "[$(date)] Mesh Core ready"
python3 system_status.py

# Запуск удаленного бота и монитора TRC20

# Запуск удаленного бота и монитора TRC20
ps aux | grep -v grep | grep -q "remote_bot.py" || nohup python ~/AntiVavilon/remote_bot.py >> ~/AntiVavilon/logs/remote_bot.log 2>&1 &
ps aux | grep -v grep | grep -q "tron_watcher.py" || nohup python ~/AntiVavilon/tron_watcher.py >> ~/AntiVavilon/logs/tron.log 2>&1 &
