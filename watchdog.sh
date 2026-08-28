#!/bin/bash

# Реальные 24/7 демоны системы AntiVavilon
declare -A SERVICES=(
    ["a18_radio_engine.py"]="python3 $HOME/AntiVavilon/a18_radio_engine.py"
    ["a23_watcher.py"]="python3 $HOME/AntiVavilon/a23_watcher.py"
    ["a18_interface.py"]="python3 $HOME/AntiVavilon/modules/a18-interface/a18_interface.py --host 127.0.0.1 --port 8766 --db $HOME/AntiVavilon/data/mustang_depot.db --project $HOME/AntiVavilon --runtime $HOME/AntiVavilon/runtime/a18-interface"
    ["bot_farm_engine.py"]="python3 $HOME/AntiVavilon/bot_farm_engine.py"
    ["a18_control_bot.py"]="python3 $HOME/AntiVavilon/a18_control_bot.py"
)

LOG_DIR="$HOME/AntiVavilon/logs"
mkdir -p "$LOG_DIR"

for SRV in "${!SERVICES[@]}"; do
    if ! pgrep -f "$SRV" > /dev/null; then
        START_CMD="${SERVICES[$SRV]}"
        
        if [ -f "$HOME/AntiVavilon/send_tg_alert.sh" ]; then
            bash "$HOME/AntiVavilon/send_tg_alert.sh" "⚠️ <b>WATCHDOG:</b> Сервис <code>${SRV}</code> упал! Автоперезапуск..."
        fi
        
        nohup $START_CMD >> "$LOG_DIR/${SRV%.py}.log" 2>&1 &
        echo "[$(date '+%Y-%m-%d %H:%M:%S')] Перезапущен демон: $SRV (PID: $!)" >> "$LOG_DIR/watchdog.log"
    fi
done
