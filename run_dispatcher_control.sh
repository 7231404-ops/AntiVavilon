#!/data/data/com.termux/files/usr/bin/bash

ROOT="$HOME/AntiVavilon"

if [ -f "$ROOT/.env.dispatcher" ]; then
    set -a
    . "$ROOT/.env.dispatcher"
    set +a
fi

exec /data/data/com.termux/files/usr/bin/python3 \
    "$ROOT/dispatcher_control.py"
