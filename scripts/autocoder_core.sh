#!/bin/bash
[ -f "$HOME/.env" ] && source "$HOME/.env"
$HOME/AntiVavilon/check_hardware.sh || exit 1

SCRIPT_NAME="$1"
CORE_LOGIC="$2"

if [ -z "$SCRIPT_NAME" ] || [ -z "$CORE_LOGIC" ]; then
  echo "Использование: ./autocoder_core.sh <script.sh> <команда_bash>"
  exit 1
fi

GEN_DIR="$HOME/AntiVavilon/scripts/generated"
mkdir -p "$GEN_DIR"
FULL_PATH="$GEN_DIR/$SCRIPT_NAME"

cat << INNER_EOF > "$FULL_PATH"
#!/bin/bash
set -e
[ -f "\$HOME/.env" ] && source "\$HOME/.env"
\$HOME/AntiVavilon/check_hardware.sh || exit 1

# --- Автоматически сгенерированный код v5.3 Diamond ---
$CORE_LOGIC

exit 0
INNER_EOF

chmod +x "$FULL_PATH"
echo "[AutoCoder] Скрипт $SCRIPT_NAME сформирован со строгим режимом set -e."
exit 0
