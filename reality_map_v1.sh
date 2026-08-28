#!/data/data/com.termux/files/usr/bin/bash

set +e

ROOT="$HOME/AntiVavilon"
OUT="$ROOT/runtime/A18_REALITY_MAP_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUT"

REPORT="$OUT/REALITY_MAP.txt"

exec > >(tee "$REPORT") 2>&1

echo "============================================================"
echo " A18.SYSTEMS — REALITY MAP v1"
echo "============================================================"
echo "DATE: $(date)"
echo "ROOT: $ROOT"
echo

echo "============================================================"
echo "1. SYSTEM"
echo "============================================================"
uname -a
echo "TERMUX_PREFIX=${PREFIX:-UNKNOWN}"
echo "HOME=$HOME"
echo "PROJECT_SIZE=$(du -sh "$ROOT" 2>/dev/null | awk '{print $1}')"
echo

echo "============================================================"
echo "2. TOP-LEVEL PROJECT AREAS"
echo "============================================================"
find "$ROOT" -maxdepth 1 -mindepth 1 -type d \
  ! -name '.git' \
  ! -name '.venv*' \
  -printf '%f\n' 2>/dev/null | sort
echo

echo "============================================================"
echo "3. DATABASE INVENTORY"
echo "============================================================"
find "$ROOT" -type f \( \
  -name '*.db' -o \
  -name '*.sqlite' -o \
  -name '*.sqlite3' \
\) \
! -path '*/.venv*/*' \
! -path '*/__pycache__/*' \
-print 2>/dev/null | sort | while read -r db; do
    SIZE=$(ls -lh "$db" 2>/dev/null | awk '{print $5}')
    echo "DB|$db|$SIZE"

    if command -v sqlite3 >/dev/null 2>&1; then
        TABLES=$(sqlite3 "$db" ".tables" 2>/dev/null | tr '\n' ' ')
        echo "TABLES|$TABLES"
    fi
done
echo

echo "============================================================"
echo "4. RUNNING PROCESSES"
echo "============================================================"
ps -ef 2>/dev/null | grep -E \
'python|telegram|bot|icecast|ffmpeg|uvicorn|gunicorn|node|cloudflared' \
| grep -v grep | head -300
echo

echo "============================================================"
echo "5. RUNIT PROCESSES"
echo "============================================================"
ps -ef 2>/dev/null | grep 'runsv ' | grep -v grep
echo

echo "============================================================"
echo "6. NETWORK CHECK"
echo "============================================================"

for PORT in 8000 8765 8080 5000 3000 443 80; do
    echo "--- PORT $PORT ---"

    if command -v curl >/dev/null 2>&1; then
        CODE=$(curl -sS -o /dev/null -w "%{http_code}" \
            --max-time 2 \
            "http://127.0.0.1:$PORT/" 2>/dev/null)

        echo "HTTP_STATUS=$CODE"
    fi
done

echo

echo "============================================================"
echo "7. CRON"
echo "============================================================"
crontab -l 2>&1
echo

echo "============================================================"
echo "8. TERMUX BOOT"
echo "============================================================"
if [ -d "$HOME/.termux/boot" ]; then
    find "$HOME/.termux/boot" -maxdepth 2 -type f -print
else
    echo "NOT_FOUND"
fi
echo

echo "============================================================"
echo "9. PROJECT URLS"
echo "============================================================"
grep -RhoE 'https?://[^"'\'' )>]+' "$ROOT" \
  --exclude-dir=.git \
  --exclude-dir=.venv \
  --exclude-dir=.venv-core \
  --exclude-dir=__pycache__ \
  --exclude='*.pyc' \
  2>/dev/null \
  | sort -u | head -500
echo

echo "============================================================"
echo "10. PROJECT MARKERS"
echo "============================================================"

grep -RniE \
'A18|AntiVavilon|Mustang|KTJ|КТЖ|Fuel|Radio.?102|Landing|Audit Growth|RUS.?T|Executive|Sheriff|Smart Lead|CRM|Kazneft|Content Factory|Music Factory' \
"$ROOT" \
--exclude-dir=.git \
--exclude-dir=.venv \
--exclude-dir=.venv-core \
--exclude-dir=__pycache__ \
--exclude='*.pyc' \
--exclude='*.log' \
2>/dev/null \
| head -1000
echo

echo "============================================================"
echo "11. ENTRYPOINT CANDIDATES"
echo "============================================================"

find "$ROOT" -maxdepth 3 -type f \( \
-name 'main.py' -o \
-name 'main_bot.py' -o \
-name 'bot.py' -o \
-name 'telegram_core.py' -o \
-name 'orchestrator.py' -o \
-name 'server.py' -o \
-name 'app.py' -o \
-name 'run.sh' -o \
-name 'run_*.sh' \
\) \
! -path '*/.venv*/*' \
! -path '*/__pycache__/*' \
-print 2>/dev/null | sort
echo

echo "============================================================"
echo "12. TESTS"
echo "============================================================"

find "$ROOT" -type f \( \
-name 'test_*.py' -o \
-name '*_test.py' \
\) \
! -path '*/.venv*/*' \
! -path '*/__pycache__/*' \
-print 2>/dev/null | sort
echo

echo "============================================================"
echo "13. GIT"
echo "============================================================"

if [ -d "$ROOT/.git" ]; then
    cd "$ROOT"

    echo "BRANCH:"
    git branch --show-current

    echo
    echo "LAST COMMITS:"
    git log --oneline -10 2>/dev/null

    echo
    echo "STATUS SUMMARY:"
    git status --short 2>/dev/null | \
      awk '
      BEGIN {
        M=0; A=0; D=0; U=0
      }
      /^ M/ {M++}
      /^ A/ {A++}
      /^ D/ {D++}
      /^\?\?/ {U++}
      END {
        print "MODIFIED="M
        print "ADDED="A
        print "DELETED="D
        print "UNTRACKED="U
      }'
fi

echo

echo "============================================================"
echo "14. SECURITY CHECK"
echo "============================================================"

echo "ENV FILES:"
find "$ROOT" -maxdepth 3 -type f \
-name '.env' \
-print 2>/dev/null

echo
echo "POTENTIAL SECRET FILES:"
find "$ROOT" -maxdepth 4 -type f \( \
-name '*.key' -o \
-name '*.pem' -o \
-name '*token*' -o \
-name '*secret*' \
\) \
! -path '*/.git/*' \
-print 2>/dev/null | head -100

echo

echo "============================================================"
echo "15. REALITY MAP — INITIAL CLASSIFICATION"
echo "============================================================"

declare -A PROJECTS

PROJECTS["A18 Core"]="a18_core.py orchestrator.py a18_control_center.py"
PROJECTS["Telegram Core"]="telegram_core.py"
PROJECTS["Mustang Depot"]="data/mustang_depot.db mustang_depot.db"
PROJECTS["Fuel"]="fuel_analyzer.py fuel_console.py fuel_bot_bridge.py"
PROJECTS["KTJ"]="ktj_module.py"
PROJECTS["Sales CRM"]="sales_crm.db a18_sales_bot.py"
PROJECTS["Radio 102"]="modules/radio102 a18_radio_player.py"
PROJECTS["Web"]="a18_web_server.py web public"
PROJECTS["Content Factory"]="content_factory modules/content_factory"
PROJECTS["Music Factory"]="music music_library_20260801_211333"
PROJECTS["RUS-T"]="rus_t/interpreter.py rus_t/tests"
PROJECTS["Kazneft"]="data/kazneft_demo.db kazneft_demo_bridge.py"
PROJECTS["A18 Interface"]="modules/a18-interface"
PROJECTS["Audit Growth OS"]="a18_audit_generator.py"
PROJECTS["GPT-SoVITS"]="GPT-SoVITS"

for NAME in "${!PROJECTS[@]}"; do
    echo
    echo "PROJECT: $NAME"

    FOUND=0

    for ITEM in ${PROJECTS[$NAME]}; do
        if [ -e "$ROOT/$ITEM" ]; then
            echo "  EXISTS: $ITEM"
            FOUND=1
        fi
    done

    if [ "$FOUND" -eq 1 ]; then
        echo "  EVIDENCE: PRESENT"
    else
        echo "  EVIDENCE: NOT_FOUND"
    fi
done

echo

echo "============================================================"
echo "16. OUTPUT"
echo "============================================================"
echo "REPORT=$REPORT"
echo "============================================================"
echo "REALITY MAP COMPLETE"
echo "============================================================"
