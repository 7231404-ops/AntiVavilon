#!/data/data/com.termux/files/usr/bin/bash
set -e
BASE="$HOME/AntiVavilon"
DATE=$(date +%F_%H%M)
TMPDIR=${TMPDIR:-$PREFIX/tmp}
mkdir -p "$TMPDIR" "$BASE/backups"
TMP_TAR="$TMPDIR/a18_${DATE}.tar.gz"
ENC_OUT="$BASE/backups/a18_${DATE}.enc"

cd "$BASE"
tar -czf "$TMP_TAR" \
  commercial/safety/safety_rules_v1.json \
  commercial/safety/a18_sovereign_rules.json \
  docs/leads/mustang_day1_manifest.sha256 \
  modules/a18_market_validation/authority/keys/secret_key.bin \
  .control_channel.env \
  antivavilon.db \
  data/snapshots/ 2>/dev/null || true

openssl enc -aes-256-cbc -salt -pbkdf2 -in "$TMP_TAR" -out "$ENC_OUT" -pass file:"$BASE/.control_channel.env"
rm -f "$TMP_TAR"
chmod 600 "$ENC_OUT"
ls -t "$BASE/backups"/a18_*.enc 2>/dev/null | tail -n +8 | xargs -r rm --
echo "[BACKUP] $ENC_OUT $(stat -c%s "$ENC_OUT") bytes"
