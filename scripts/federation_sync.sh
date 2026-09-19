#!/data/data/com.termux/files/usr/bin/bash
# A18 FEDERATION P2P ENGINE
set -e
BASE="$HOME/AntiVavilon"
cd "$BASE"

SNAP_FILE="federation/outbox/snap_$(date +%Y%m%d_%H%M)_Kostanay.json"
SEAL=$(sha256sum commercial/safety/safety_rules_v1.json | cut -d' ' -f1)

cat > "$SNAP_FILE" << EOF
{
  "node": "Kostanay_A18_Core",
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "seal": "$SEAL",
  "vector": "0+0=1"
}
EOF

# Tailscale P2P Sync (если задан IP второго узла)
if [ -n "$FED_PEER_IP" ]; then
  rsync -avz "$SNAP_FILE" "root@${FED_PEER_IP}:~/AntiVavilon/federation/peers/" 2>/dev/null || true
fi

# Syncthing / Local offline Sync
SYNC_DIR="$HOME/Sync/A18_Federation"
if [ -d "$SYNC_DIR" ]; then
  cp "$SNAP_FILE" "$SYNC_DIR/"
fi
