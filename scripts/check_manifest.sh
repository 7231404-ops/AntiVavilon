#!/data/data/com.termux/files/usr/bin/bash
BASE="$HOME/AntiVavilon"
cd "$BASE"

python3 - << 'PY'
import sys
from modules.a18_core.verification.evidence_gate import EvidenceGate
try:
    g = EvidenceGate()
    v = g.verify({'rule_id': 'BOT-30.1'})
    sys.exit(0 if v.get('decision') == 'ALLOW' and v.get('seal') == 'VERIFIED' else 1)
except Exception as e:
    print(f"[GATE FAIL] {e}")
    sys.exit(1)
PY

if [ $? -ne 0 ]; then
  TOKEN=$(grep '^TELEGRAM_BOT_TOKEN=' "$BASE/.control_channel.env" | cut -d= -f2- | tr -d '"'\'' ')
  CHAT_ID=$(grep '^CONTROL_CHAT_ID=' "$BASE/.control_channel.env" | cut -d= -f2- | tr -d '"'\'' ')
  [ -n "$TOKEN" ] && [ -n "$CHAT_ID" ] && curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
    -d chat_id="${CHAT_ID}" \
    -d text="🚨 [GATE 30.1] HASH_SEAL_MISMATCH или JSON CORRUPTED — узел в BLOCK. Проверьте safety_rules_v1.json!" >/dev/null
  exit 1
fi
