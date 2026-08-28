#!/data/data/com.termux/files/usr/bin/bash

# ============================================================
# A18.SYSTEMS — REALITY MAP V2
# Read-only audit of ~/AntiVavilon
# ============================================================

set +e

ROOT="${ROOT:-$HOME/AntiVavilon}"
OUT="$ROOT/reality_map_v2_$(date +%Y%m%d_%H%M%S).txt"

mkdir -p "$ROOT"

exec > >(tee "$OUT") 2>&1

echo "============================================================"
echo " A18.SYSTEMS — REALITY MAP V2"
echo " READ-ONLY AUDIT"
echo "============================================================"
echo "DATE: $(date)"
echo "ROOT: $ROOT"
echo "HOST: $(hostname 2>/dev/null || echo unknown)"
echo

if [ ! -d "$ROOT" ]; then
    echo "[FATAL] Project root not found: $ROOT"
    exit 1
fi

cd "$ROOT" || exit 1

section() {
    echo
    echo "============================================================"
    echo "$1"
    echo "============================================================"
}

safe_count() {
    find "$@" 2>/dev/null | wc -l
}

# ------------------------------------------------------------
# 1. SYSTEM
# ------------------------------------------------------------

section "01. SYSTEM"

echo "PWD: $(pwd)"
echo "USER: ${USER:-unknown}"
echo "HOME: ${HOME:-unknown}"
echo "SHELL: ${SHELL:-unknown}"
echo "TERMUX_PREFIX: ${PREFIX:-unknown}"

echo
echo "--- CPU ---"
nproc 2>/dev/null || true

echo
echo "--- MEMORY ---"
free -h 2>/dev/null || true

echo
echo "--- STORAGE ---"
df -h "$HOME" 2>/dev/null || true

# ------------------------------------------------------------
# 2. PROJECT STRUCTURE
# ------------------------------------------------------------

section "02. PROJECT STRUCTURE"

echo "Top-level:"
find "$ROOT" -maxdepth 1 -mindepth 1 -printf '%f\n' 2>/dev/null | sort

echo
echo "Directories:"
find "$ROOT" \
    -type d \
    -not -path '*/.git/*' \
    -not -path '*/.venv/*' \
    -not -path '*/venv/*' \
    -not -path '*/__pycache__/*' \
    -not -path '*/backups/*' \
    2>/dev/null | sed "s#^$ROOT##" | sort | head -300

# ------------------------------------------------------------
# 3. FILE COUNTS
# ------------------------------------------------------------

section "03. FILE COUNTS"

echo "Python:"
find "$ROOT" -type f -name '*.py' \
    -not -path '*/.git/*' \
    -not -path '*/backups/*' \
    2>/dev/null | wc -l

echo "Shell:"
find "$ROOT" -type f -name '*.sh' \
    -not -path '*/.git/*' \
    -not -path '*/backups/*' \
    2>/dev/null | wc -l

echo "SQLite:"
find "$ROOT" -type f \( -name '*.db' -o -name '*.sqlite' -o -name '*.sqlite3' \) \
    -not -path '*/backups/*' \
    2>/dev/null | wc -l

echo "JSON:"
find "$ROOT" -type f -name '*.json' \
    -not -path '*/backups/*' \
    2>/dev/null | wc -l

# ------------------------------------------------------------
# 4. RUNNING PROCESSES
# ------------------------------------------------------------

section "04. RUNNING PROCESSES"

ps -ef 2>/dev/null | grep -Ei \
'python|telegram|bot|icecast|ffmpeg|uvicorn|gunicorn|node|cloudflared|nginx|runsv' \
| grep -v grep || echo "No matching processes"

# ------------------------------------------------------------
# 5. LISTENING PORTS
# ------------------------------------------------------------

section "05. LISTENING PORTS"

if command -v ss >/dev/null 2>&1; then
    ss -lntp 2>/dev/null || ss -lnt 2>/dev/null
elif command -v netstat >/dev/null 2>&1; then
    netstat -lnt 2>/dev/null
else
    echo "ss/netstat not available"
fi

# ------------------------------------------------------------
# 6. RUNIT SERVICES
# ------------------------------------------------------------

section "06. RUNIT SERVICES"

if command -v sv >/dev/null 2>&1; then
    echo "Available sv:"
    sv status 2>/dev/null || true
else
    echo "sv not available"
fi

if [ -d "$PREFIX/var/service" ]; then
    echo
    echo "Termux runit services:"
    find "$PREFIX/var/service" -maxdepth 1 -mindepth 1 \
        -printf '%f\n' 2>/dev/null | sort
fi

# ------------------------------------------------------------
# 7. ENVIRONMENT FILES — NAMES ONLY
# ------------------------------------------------------------

section "07. ENVIRONMENT / CONFIG FILES"

find "$ROOT" -type f \
    \( -name '.env' -o -name '*.env' -o -name '*.env.*' \) \
    -not -path '*/backups/*' \
    -not -path '*/.git/*' \
    2>/dev/null | sort

echo
echo "IMPORTANT: contents are intentionally NOT printed."

# ------------------------------------------------------------
# 8. DATABASE INVENTORY
# ------------------------------------------------------------

section "08. DATABASE INVENTORY"

find "$ROOT" -type f \
    \( -name '*.db' -o -name '*.sqlite' -o -name '*.sqlite3' \) \
    -not -path '*/backups/*' \
    2>/dev/null \
    | sort \
    | while read -r f; do
        size=$(du -h "$f" 2>/dev/null | awk '{print $1}')
        echo "$size | $f"
      done

# ------------------------------------------------------------
# 9. TELEGRAM / BOT INVENTORY
# ------------------------------------------------------------

section "09. TELEGRAM / BOT INVENTORY"

echo "--- Telegram-related files ---"

find "$ROOT" -type f \
    \( \
        -iname '*telegram*' -o \
        -iname '*bot*.py' -o \
        -iname '*dispatcher*' -o \
        -iname '*tele*.py' \
    \) \
    -not -path '*/backups/*' \
    -not -path '*/.git/*' \
    2>/dev/null \
    | sort

echo
echo "--- Telegram libraries/imports ---"

grep -RIlE \
    'aiogram|telebot|telethon|telegram\.ext|TelegramClient' \
    "$ROOT" \
    --include='*.py' \
    --exclude-dir=.git \
    --exclude-dir=backups \
    --exclude-dir=__pycache__ \
    2>/dev/null \
    | sort

echo
echo "--- Telegram environment variable NAMES ---"

grep -RhoE \
    '(TELEGRAM_[A-Z0-9_]+|A18_[A-Z0-9_]*TOKEN|BOT_TOKEN|CHAT_ID|ADMIN_ID)' \
    "$ROOT" \
    --include='*.py' \
    --include='*.sh' \
    --include='.env*' \
    --exclude-dir=.git \
    --exclude-dir=backups \
    2>/dev/null \
    | sort -u

# ------------------------------------------------------------
# 10. SERVICES / EXECUTABLES
# ------------------------------------------------------------

section "10. SERVICES / EXECUTABLES"

for cmd in \
    python python3 \
    pip pip3 \
    ffmpeg \
    icecast \
    curl \
    wget \
    git \
    node npm \
    cloudflared \
    nginx \
    uvicorn \
    gunicorn \
    sv \
    sqlite3
do
    if command -v "$cmd" >/dev/null 2>&1; then
        printf "%-15s AVAILABLE  %s\n" "$cmd" "$(command -v "$cmd")"
    else
        printf "%-15s NOT_FOUND\n" "$cmd"
    fi
done

# ------------------------------------------------------------
# 11. IMPORTANT PROJECT FILES
# ------------------------------------------------------------

section "11. IMPORTANT PROJECT FILES"

for name in \
    telegram_core.py \
    main_bot.py \
    bot.py \
    checker.py \
    watchdog.py \
    dispatcher_control.py \
    a18_scheduler.py \
    a18_web_server.py \
    a18_tele_dispatcher.py \
    network_nodes_bridge.py \
    fuel_write_bridge.py \
    sip_bypass.py \
    reality_map_v1.sh \
    reality_map_v2.sh
do
    if [ -f "$ROOT/$name" ]; then
        echo "[FOUND] $name"
    fi
done

# ------------------------------------------------------------
# 12. URL INVENTORY
# ------------------------------------------------------------

section "12. URL INVENTORY"

echo "URLs found in active project code:"
grep -RhoE \
'https?://[^"'\''[:space:]<>)\]]+' \
"$ROOT" \
--include='*.py' \
--include='*.sh' \
--include='*.js' \
--include='*.json' \
--include='*.html' \
--exclude-dir=.git \
--exclude-dir=backups \
--exclude-dir=__pycache__ \
2>/dev/null \
| sed 's/[),;]$//' \
| sort -u \
| head -500

# ------------------------------------------------------------
# 13. SECURITY — SECRET-LIKE FILE NAMES
# ------------------------------------------------------------

section "13. SECURITY — SECRET-LIKE FILES"

find "$ROOT" -type f \
    \( \
        -iname '*.token' -o \
        -iname '*.key' -o \
        -iname '*.pem' -o \
        -iname '*.secret' -o \
        -iname '*credential*' \
    \) \
    -not -path '*/backups/*' \
    -not -path '*/.git/*' \
    2>/dev/null \
    | sort

# ------------------------------------------------------------
# 14. SECURITY — POSSIBLE SECRET REFERENCES
# ------------------------------------------------------------

section "14. SECURITY — POSSIBLE SECRET REFERENCES"

echo "The audit reports FILE:LINE only."
echo "Secret values are NOT printed."

grep -RInE \
    '(BOT_TOKEN|TELEGRAM_BOT_TOKEN|API_KEY|SECRET_KEY|ACCESS_TOKEN|AUTH_TOKEN|PASSWORD|GUMROAD_ACCESS_TOKEN|RADIO102_.*PASSWORD)[[:space:]]*=' \
    "$ROOT" \
    --include='*.py' \
    --include='*.sh' \
    --include='*.env' \
    --include='*.env.*' \
    --exclude-dir=.git \
    --exclude-dir=backups \
    --exclude-dir=__pycache__ \
    2>/dev/null \
    | sed -E 's/(=)[^[:space:]]+/\1[REDACTED]/g' \
    | head -500

# ------------------------------------------------------------
# 15. GIT STATUS
# ------------------------------------------------------------

section "15. GIT STATUS"

if [ -d "$ROOT/.git" ]; then
    git -C "$ROOT" status --short 2>/dev/null || true
    echo
    git -C "$ROOT" branch --show-current 2>/dev/null || true
else
    echo "Git repository not detected"
fi

# ------------------------------------------------------------
# 16. LARGE FILES
# ------------------------------------------------------------

section "16. LARGE ACTIVE FILES"

find "$ROOT" -type f \
    -not -path '*/.git/*' \
    -not -path '*/backups/*' \
    -not -path '*/__pycache__/*' \
    -size +10M \
    -printf '%s %p\n' \
    2>/dev/null \
    | sort -nr \
    | head -50

# ------------------------------------------------------------
# 17. RECENTLY MODIFIED ACTIVE FILES
# ------------------------------------------------------------

section "17. RECENTLY MODIFIED ACTIVE FILES"

find "$ROOT" -type f \
    -not -path '*/.git/*' \
    -not -path '*/backups/*' \
    -not -path '*/__pycache__/*' \
    -printf '%T@ %TY-%Tm-%Td %TH:%TM %p\n' \
    2>/dev/null \
    | sort -nr \
    | head -100

# ------------------------------------------------------------
# 18. PROJECT MAP
# ------------------------------------------------------------

section "18. PROJECT MAP"

echo "--- Python entry points ---"

find "$ROOT" -maxdepth 3 -type f -name '*.py' \
    -not -path '*/backups/*' \
    -not -path '*/__pycache__/*' \
    2>/dev/null \
    | sort

echo
echo "--- Shell entry points ---"

find "$ROOT" -maxdepth 3 -type f -name '*.sh' \
    -not -path '*/backups/*' \
    2>/dev/null \
    | sort

# ------------------------------------------------------------
# 19. FINAL SUMMARY
# ------------------------------------------------------------

section "19. FINAL SUMMARY"

PY_COUNT=$(find "$ROOT" -type f -name '*.py' \
    -not -path '*/.git/*' \
    -not -path '*/backups/*' \
    2>/dev/null | wc -l)

SH_COUNT=$(find "$ROOT" -type f -name '*.sh' \
    -not -path '*/.git/*' \
    -not -path '*/backups/*' \
    2>/dev/null | wc -l)

DB_COUNT=$(find "$ROOT" -type f \
    \( -name '*.db' -o -name '*.sqlite' -o -name '*.sqlite3' \) \
    -not -path '*/backups/*' \
    2>/dev/null | wc -l)

ENV_COUNT=$(find "$ROOT" -type f \
    \( -name '.env' -o -name '*.env' -o -name '*.env.*' \) \
    -not -path '*/backups/*' \
    2>/dev/null | wc -l)

echo "Python files : $PY_COUNT"
echo "Shell files  : $SH_COUNT"
echo "Databases    : $DB_COUNT"
echo "ENV files    : $ENV_COUNT"
echo
echo "AUDIT REPORT:"
echo "$OUT"
echo
echo "============================================================"
echo " REALITY MAP V2 — AUDIT COMPLETE"
echo "============================================================"
