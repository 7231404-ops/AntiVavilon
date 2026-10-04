#!/data/data/com.termux/files/usr/bin/bash

set +e

BASE="$HOME/AntiVavilon"
OUT="$BASE/logs/full_phone_audit_$(date +%Y%m%d_%H%M%S).txt"

exec > >(tee "$OUT") 2>&1

echo "============================================================"
echo "A18 / ANTIVAVILON FULL PHONE AUDIT"
echo "Started: $(date)"
echo "Host: $(hostname 2>/dev/null)"
echo "============================================================"

echo
echo "=== 1. SYSTEM ==="
uname -a
getprop ro.build.version.release 2>/dev/null
getprop ro.product.model 2>/dev/null
getprop ro.product.cpu.abi 2>/dev/null
echo "Termux: $(termux-info 2>/dev/null | head -20)"

echo
echo "=== 2. STORAGE ==="
df -h "$HOME" "$PREFIX" /data 2>/dev/null
echo "--- AntiVavilon size ---"
du -sh "$BASE" 2>/dev/null

echo
echo "=== 3. LARGEST ANTIVAVILON DIRECTORIES ==="
du -h -d 2 "$BASE" 2>/dev/null | sort -h | tail -30

echo
echo "=== 4. LARGEST FILES UNDER ANTIVAVILON ==="
find "$BASE" -type f -printf '%s %p\n' 2>/dev/null |
sort -n | tail -30 |
awk '{
  size=$1; $1="";
  if (size >= 1073741824) printf "%.2f GB %s\n",size/1073741824,$0;
  else if (size >= 1048576) printf "%.2f MB %s\n",size/1048576,$0;
  else printf "%.2f KB %s\n",size/1024,$0;
}'

echo
echo "=== 5. PROCESSES ==="
ps -ef 2>/dev/null | head -120

echo
echo "=== 6. RUNSVDIR / SERVICES ==="
ps -ef 2>/dev/null | grep -E '[r]unsv|[r]unsvdir|[s]vlogd|[c]rond' || true

echo
echo "=== 7. CRONTAB ==="
crontab -l 2>/dev/null

echo
echo "=== 8. LISTENING TCP SOCKETS ==="
ss -lntp 2>/dev/null || netstat -lntp 2>/dev/null

echo
echo "=== 9. IMPORTANT HTTP PORT CHECK ==="
for p in 5000 8080 8081 8501 8766 8888 9005 1517; do
    if command -v curl >/dev/null 2>&1; then
        code=$(curl -sS -o /dev/null -w '%{http_code}' \
          --connect-timeout 2 "http://127.0.0.1:$p/" 2>/dev/null)
        printf "PORT %-5s HTTP %s\n" "$p" "$code"
    fi
done

echo
echo "=== 10. SECRET FILE INVENTORY ==="
find "$BASE" -type f \
  \( -name '*.env' -o -name '*.vault' -o -iname '*secret*' \
     -o -iname '*.key' -o -iname '*.pem' \) \
  -not -path '*/node_modules/*' \
  -print 2>/dev/null | sort

echo
echo "=== 11. SECRET FILE PERMISSIONS ==="
find "$BASE" -type f \
  \( -name '*.env' -o -name '*.vault' -o -iname '*secret*' \
     -o -iname '*.key' -o -iname '*.pem' \) \
  -not -path '*/node_modules/*' \
  -print0 2>/dev/null |
while IFS= read -r -d '' f; do
    stat -c '%a %U:%G %n' "$f" 2>/dev/null
done

for f in "$BASE/.env" "$BASE/.env.vault" \
         "$BASE/.control_channel.env" \
         "$HOME/.control_channel.env"; do
    [ -f "$f" ] && stat -c '%a %U:%G %n' "$f" 2>/dev/null
done

echo
echo
echo "=== 12. TELEGRAM CONFIG LOCATIONS ==="
echo "--- Known Telegram config files ---"
for f in "$BASE/.env" "$BASE/.env.vault" "$BASE/.control_channel.env" "$HOME/.control_channel.env"; do
    if [ -f "$f" ]; then
        stat -c "%a %U:%G %n" "$f" 2>/dev/null
    fi
done

echo "--- Telegram references in code/config only ---"
find "$BASE" -type f \
  \( -name "*.py" -o -name "*.sh" -o -name "*.env" -o -name "*.yaml" \
     -o -name "*.yml" -o -name "*.toml" -o -name "*.json" \
     -o -name "*.ini" -o -name "*.conf" \) \
  -not -path "*/.git/*" \
  -not -path "*/node_modules/*" \
  -not -path "*/venv/*" \
  -not -path "*/__pycache__/*" \
  -print0 2>/dev/null |
while IFS= read -r -d "" f; do
    grep -IlE "TELEGRAM_BOT_TOKEN|TELEGRAM_CHAT_ID" "$f" 2>/dev/null
done | sort -u

echo
echo "=== 13. OLD .telegram.env REFERENCES ==="
grep -RIn "config/\.telegram\.env" "$BASE/scripts" "$BASE" \
  --include="*.py" --include="*.sh" --include="*.txt" \
  --exclude-dir=.git --exclude-dir=node_modules \
  2>/dev/null | head -100 || true

echo
echo "=== 14. TELEGRAM VALUES — HASH ONLY ==="
for f in "$BASE/.env" "$HOME/.control_channel.env"; do
    if [ -f "$f" ]; then
        echo "--- $f ---"
        awk -F= '
        /^[[:space:]]*TELEGRAM_CHAT_ID[[:space:]]*=/ {
            n++
            v=$2
            cmd="printf \"%s\" \"" v "\" | sha256sum"
            cmd | getline h
            close(cmd)
            sub(/[[:space:]].*$/, "", h)
            printf "CHAT_ID_%d SHA256=%s\n", n, h
        }
        /^[[:space:]]*TELEGRAM_BOT_TOKEN[[:space:]]*=/ {
            n2++
            v=$2
            cmd="printf \"%s\" \"" v "\" | sha256sum"
            cmd | getline h
            close(cmd)
            sub(/[[:space:]].*$/, "", h)
            printf "BOT_TOKEN_%d SHA256=%s\n", n2, h
        }' "$f" 2>/dev/null
    fi
done

echo "=== 15. GIT STATUS ==="
cd "$BASE"
git status --short 2>/dev/null
git diff --stat 2>/dev/null
git diff -- send_status.py 2>/dev/null

echo
echo "=== 16. SQLITE INVENTORY ==="
find "$BASE" -type f \
  \( -name '*.db' -o -name '*.sqlite' -o -name '*.sqlite3' \) \
  -not -path '*/node_modules/*' \
  -print0 2>/dev/null |
while IFS= read -r -d '' f; do
    stat -c '%s %n' "$f" 2>/dev/null
done | sort -n | tail -50

echo
echo "=== 17. MUSTANG DB — READ-ONLY IDENTITY ==="
MUSTANG="$BASE/data/mustang_depot.db"
[ -f "$MUSTANG" ] && {
    stat -c '%s bytes %n' "$MUSTANG"
    sha256sum "$MUSTANG"
}

echo
echo "=== 18. WORLD-WRITABLE FILES ==="
find "$BASE" -type f -perm -0002 \
  -not -path '*/node_modules/*' \
  -print 2>/dev/null | head -100

echo
echo "=== 19. SETUID / SETGID UNDER HOME ==="
find "$HOME" -type f \( -perm -4000 -o -perm -2000 \) \
  -print 2>/dev/null | head -100

echo
echo "=== 20. PYTHON / NODE / SERVER PROCESSES ==="
ps -ef 2>/dev/null |
grep -E '[p]ython|[n]ode|[g]unicorn|[f]lask|[d]arkhttpd|[c]loudflared' |
head -150

echo
echo "=== 21. RECENT ERROR LOGS ==="
find "$BASE/logs" "$BASE/var/log" \
  -type f -mtime -2 \
  \( -name '*.log' -o -name '*.err' \) \
  -print 2>/dev/null |
while IFS= read -r f; do
    echo "--- $f ---"
    tail -20 "$f" 2>/dev/null
done | tail -500

echo
echo "============================================================"
echo "AUDIT FINISHED: $(date)"
echo "REPORT: $OUT"
echo "============================================================"
