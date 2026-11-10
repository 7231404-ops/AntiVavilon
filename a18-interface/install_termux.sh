#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
umask 077

PROJECT="${HOME}/AntiVavilon"
SOURCE="$(cd "$(dirname "$0")" && pwd)"
TARGET="${PROJECT}/modules/a18-interface"
SERVICE="${PREFIX:-/data/data/com.termux/files/usr}/var/service/a18-interface"
STAMP="$(date +%Y%m%d_%H%M%S)"
BACKUP="${PROJECT}/backups/a18-interface_${STAMP}"

test -d "$PROJECT"
test -f "$PROJECT/data/mustang_depot.db"
python3 -m py_compile "$SOURCE/a18_interface.py"

if [ -e "$TARGET" ]; then
  mkdir -p "$BACKUP"
  cp -a "$TARGET" "$BACKUP/module_before"
fi

mkdir -p "$TARGET/static" "$PROJECT/logs/runit/a18-interface"
install -m 700 "$SOURCE/a18_interface.py" "$TARGET/a18_interface.py"
install -m 600 "$SOURCE/static/index.html" "$TARGET/static/index.html"
install -m 700 "$SOURCE/run.sh" "$TARGET/run.sh"

tmp="${SERVICE}.tmp.$$"
mkdir -p "$tmp/log"
cat > "$tmp/run" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
exec "$TARGET/run.sh"
EOF
cat > "$tmp/log/run" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
exec svlogd -tt "$PROJECT/logs/runit/a18-interface"
EOF
chmod 700 "$tmp/run" "$tmp/log/run"

if [ -e "$SERVICE" ]; then
  mkdir -p "$BACKUP"
  sv down "$SERVICE" || true
  mv "$SERVICE" "$BACKUP/service_before"
fi
mv "$tmp" "$SERVICE"
sv up "$SERVICE"
sleep 2

status="$(sv status "$SERVICE")"
printf '%s\n' "$status"
printf '%s\n' "$status" | grep -q '^run:'
curl -fsS http://127.0.0.1:8765/api/health
printf '\nA18_INTERFACE_INSTALL=PASS\n'
printf 'OPEN=http://127.0.0.1:8765\n'
