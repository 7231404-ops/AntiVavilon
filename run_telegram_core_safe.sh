#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail
umask 077

PROJECT="$HOME/AntiVavilon"
VENV="$PROJECT/.venv-core"
PYTHON="$VENV/bin/python"
CORE="$PROJECT/telegram_core.py"
ENV_FILE="$PROJECT/.env.dispatcher"
DATABASE="$PROJECT/data/mustang_depot.db"
LOCK_FILE="$PROJECT/runtime/a18-system-bot.lock"

fail() {
    echo "RUNNER_STOP: $*" >&2
    exit 1
}

[ -x "$PYTHON" ] ||
    fail "Python виртуального окружения не найден"

[ -f "$CORE" ] ||
    fail "telegram_core.py не найден"

[ -f "$ENV_FILE" ] ||
    fail ".env.dispatcher не найден"

[ -f "$DATABASE" ] ||
    fail "mustang_depot.db не найдена"

[ "$(stat -c '%a' "$ENV_FILE")" = "600" ] ||
    fail "права .env.dispatcher должны быть 600"

DATABASE_CHECK="$(
    sqlite3 "$DATABASE" \
        'PRAGMA integrity_check;'
)"

[ "$DATABASE_CHECK" = "ok" ] ||
    fail "integrity_check=$DATABASE_CHECK"

set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a

[ -n "${TELEGRAM_BOT_TOKEN:-}" ] ||
    fail "TELEGRAM_BOT_TOKEN отсутствует"

[ -n "${TELEGRAM_CHAT_ID:-}" ] ||
    fail "TELEGRAM_CHAT_ID отсутствует"

# Совместимость со старыми именами переменных.
export BOT_TOKEN="${BOT_TOKEN:-$TELEGRAM_BOT_TOKEN}"
export CHAT_ID="${CHAT_ID:-$TELEGRAM_CHAT_ID}"
export PYTHONUNBUFFERED=1

mkdir -p "$PROJECT/runtime"

# FD 9 удерживает singleton-lock.
# После exec runit управляет непосредственно Python,
# поэтому SIGTERM больше не теряется внутри flock.
exec 9>"$LOCK_FILE"

if ! flock -n 9; then
    echo \
        "RUNNER_STOP: второй экземпляр A18 System Core запрещён" \
        >&2
    exit 75
fi

cd "$PROJECT"

exec "$PYTHON" "$CORE"
