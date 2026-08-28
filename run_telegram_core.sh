#!/data/data/com.termux/files/usr/bin/bash

ROOT="$HOME/AntiVavilon"

if [ ! -f "$ROOT/.env.dispatcher" ]; then
    echo "❌ Отсутствует $ROOT/.env.dispatcher"
    exit 1
fi

set -a
. "$ROOT/.env.dispatcher"

if [ -f "$ROOT/.env.cloudflare" ]; then
    . "$ROOT/.env.cloudflare"
else
    echo "⚠️ Отсутствует $ROOT/.env.cloudflare; AI отключён"
fi

set +a

exec /data/data/com.termux/files/usr/bin/python3 \
    "$ROOT/telegram_core.py"
