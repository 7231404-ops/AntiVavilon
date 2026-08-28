#!/bin/bash
if ! pgrep -f "python3 app.py" > /dev/null; then
    echo "[$(date)] Process down. Restarting A18..." >> ~/AntiVavilon/watchdog.log
    cd ~/AntiVavilon && ./a18_start.sh
fi
