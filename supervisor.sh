#!/bin/bash
BASE_DIR="$HOME/AntiVavilon"
CF_CONFIG="$HOME/.cloudflared/config.yml"

while true; do
    if ! pgrep -f "web3d_server.py" > /dev/null; then
        nohup python3 $BASE_DIR/web3d_server.py > $BASE_DIR/data/web3d.log 2>&1 &
    fi

    if ! pgrep -f "cloudflared.*a18-prod" > /dev/null; then
        nohup cloudflared tunnel --config $CF_CONFIG run a18-prod > $BASE_DIR/data/cloudflared.log 2>&1 &
    fi

    if ! pgrep -f "a18_admin_bot.py" > /dev/null; then
        nohup python3 $BASE_DIR/a18_admin_bot.py > $BASE_DIR/data/bot.log 2>&1 &
    fi

    sleep 10
done
