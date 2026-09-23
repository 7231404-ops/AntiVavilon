#!/bin/bash
set -euo pipefail

command -v jq >/dev/null 2>&1 || { echo "❌ jq не найден"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "❌ python3 не найден"; exit 1; }
command -v timeout >/dev/null 2>&1 || { echo "❌ timeout не найден"; exit 1; }

SCRIPT_TO_TEST="${1:-}"
MEMORY_ID="${2:-}"
MODE="${3:-}"

if [[ -z "$SCRIPT_TO_TEST" || -z "$MEMORY_ID" ]]; then
    echo "Usage: $0 <script_path> <memory_id> [--dry-run|--force]"
    exit 1
fi

if [[ ! -f "$SCRIPT_TO_TEST" ]]; then
    echo "❌ Скрипт не найден: $SCRIPT_TO_TEST"
    exit 1
fi

BASE_TMP="${TMPDIR:-$HOME/AntiVavilon/tmp}"
SANDBOX_DIR="$BASE_TMP/sandbox_$$"
mkdir -p "$SANDBOX_DIR"
trap 'rm -rf "$SANDBOX_DIR"' EXIT

cp "$HOME/AntiVavilon/a18_ledger.db" "$SANDBOX_DIR/a18_ledger.db"

START_TIME=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
set +e
STDOUT_RAW=$(timeout 30s "$SCRIPT_TO_TEST" "$SANDBOX_DIR/a18_ledger.db" 2> "$SANDBOX_DIR/stderr.log")
RET_CODE=$?
STDERR_RAW=$(cat "$SANDBOX_DIR/stderr.log" 2>/dev/null || true)
set -e

STDOUT_LOG=$(printf "%s" "$STDOUT_RAW" | head -c 50000)
STDERR_LOG=$(printf "%s" "$STDERR_RAW" | head -c 20000)

EVIDENCE_JSON=$(jq -n \
  --argjson rc "$RET_CODE" \
  --arg out "$STDOUT_LOG" \
  --arg err "$STDERR_LOG" \
  --arg cmd "$SCRIPT_TO_TEST" \
  --arg ts "$START_TIME" \
  '{returncode: $rc, stdout: $out, stderr: $err, command: $cmd, timestamp: $ts}')

if [[ "$MODE" == "--dry-run" ]]; then
    echo "🧪 DRY-RUN: Код возврата $RET_CODE. База Prod не затронута."
    exit 0
fi

if [[ "$RET_CODE" -eq 0 ]]; then
    cp "$SANDBOX_DIR/a18_ledger.db" "$HOME/AntiVavilon/a18_ledger.db"
    echo "✅ SANDBOX SUCCESS: Изменения задеплоены в Prod"
elif [[ "$MODE" == "--force" ]]; then
    echo "⚠️ FORCE: Ошибка $RET_CODE проигнорирована по флагу --force."
else
    echo "⛔ SANDBOX FAIL: Изменения уничтожены (код $RET_CODE)"
fi

python3 "$HOME/AntiVavilon/scripts/learning_gate.py" "$MEMORY_ID" "$EVIDENCE_JSON"
