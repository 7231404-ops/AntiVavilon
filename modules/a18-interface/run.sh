#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
umask 077

PROJECT="${HOME}/AntiVavilon"
MODULE="${PROJECT}/modules/a18-interface"
DB="${PROJECT}/data/mustang_depot.db"

test -f "$DB"
test -x "$MODULE/a18_interface.py"

exec python3 "$MODULE/a18_interface.py" \
  --host 127.0.0.1 \
  --port 8766 \
  --db "$DB" \
  --project "$PROJECT" \
  --runtime "$PROJECT/runtime/a18-interface"
