#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
VAULT="/data/data/com.termux/files/home/AntiVavilon/.env.vault"
if [[ -f "$VAULT" ]]; then
    set -a
    source "$VAULT"
    set +a
fi
exec /data/data/com.termux/files/home/AntiVavilon/tch20_v2/scripts/telegram_reporter.sh "$@"
