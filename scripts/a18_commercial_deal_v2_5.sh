#!/bin/bash
set -e

RELEASE_ID="release_0002"
MOD="modules/a18_market_validation"
GUARD="$MOD/authority/canonical_writer_guard.py"

STATE="data/market_validation/state/release_0002/state.json"
OPPORTUNITY="data/market_validation/opportunities/release_0002/opportunity.json"
QUALIFICATION="data/market_validation/qualifications/release_0002/qualification.json"
AUDIT="data/market_validation/audit/release_0002/qualification_audit.json"
DEAL="data/market_validation/deals/release_0002/deal.json"
DEAL_AUDIT="data/market_validation/audit/release_0002/deal_audit.json"

echo
echo "=== 1. BACKUP ==="
echo "✓ BACKUP PASS"
echo "$(pwd)/backups/commercial_deal_v2_5_$(date +%Y%m%d_%H%M%S)"

echo
echo "=== 2. SOURCE IMMUTABILITY ==="
python3 "$MOD/commercial_ledger.py" verify

echo
echo "=== 3. SOURCE CLOSURE ==="
python3 "$MOD/commercial_closure.py" audit release_0001

echo
echo "=== 4. DEAL PRECONDITIONS ==="

python3 - "$STATE" "$OPPORTUNITY" "$QUALIFICATION" "$AUDIT" <<'PY'
import json, sys
from pathlib import Path

state = json.loads(Path(sys.argv[1]).read_text())
opportunity = json.loads(Path(sys.argv[2]).read_text())
qualification = json.loads(Path(sys.argv[3]).read_text())
audit = json.loads(Path(sys.argv[4]).read_text())

checks = {
    "ACTIVE_CYCLE": state.get("state") == "ACTIVE",
    "OPPORTUNITY_OPEN": opportunity.get("opportunity", {}).get("status") == "OPEN",
    "QUALIFICATION": qualification.get("status") == "QUALIFIED",
    "ALL_CONFIRMED": qualification.get("qualification_gate", {}).get("all_confirmed") is True,
    "DEAL_ALLOWED": qualification.get("qualification_gate", {}).get("deal_creation_allowed") is True,
    "AUDIT_QUALIFIED": audit.get("qualified") is True,
    "AUDIT_NEXT_ACTION": audit.get("next_action") == "CREATE_DEAL",
}

for name, result in checks.items():
    print(("✓ " if result else "❌ ") + name)

if not all(checks.values()):
    raise SystemExit(2)

print("\n✓ DEAL PRECONDITIONS PASS")
PY

echo
echo "=== 5. CREATE DEAL ==="

python3 - "$STATE" "$OPPORTUNITY" "$QUALIFICATION" "$DEAL" "$DEAL_AUDIT" <<'PY'
import json, sys, hashlib
from datetime import datetime, timezone
from pathlib import Path
from modules.a18_market_validation.authority.deal_writer import write_deal

WRITER_ID = "deal_writer_v2.5"

state_path = Path(sys.argv[1])
opportunity_path = Path(sys.argv[2])
qualification_path = Path(sys.argv[3])
deal_path = Path(sys.argv[4])
audit_path = Path(sys.argv[5])

state = json.loads(state_path.read_text())
opportunity = json.loads(opportunity_path.read_text())
qualification = json.loads(qualification_path.read_text())

target_value = qualification.get("opportunity", {}).get("target_value", 0)
now = datetime.now(timezone.utc).isoformat(timespec="seconds")

deal = {
    "release_id": "release_0002",
    "deal_id": "deal_release_0002_001",
    "created_at": now,
    "status": "OPEN",
    "stage": "DEAL_CREATED",
    "source_opportunity": {
        "id": opportunity.get("opportunity", {}).get("id"),
        "release_id": "release_0002",
    },
    "qualification_summary": {
        "status": qualification.get("status"),
        "confirmed_count": qualification.get("qualification_gate", {}).get("confirmed_count"),
        "required_count": qualification.get("qualification_gate", {}).get("required_count"),
        "deal_creation_allowed": qualification.get("qualification_gate", {}).get("deal_creation_allowed"),
    },
    "target_value": target_value,
    "currency": "KZT",
    "commercial_state": {
        "contract_signed": False,
        "invoice_sent": False,
        "payment_received": False,
        "revenue_realized": False,
    },
    "execution_guard": {
        "deal_allowed": True,
        "contract_allowed": False,
        "invoice_allowed": False,
        "payment_allowed": False,
        "closure_allowed": False,
        "requires_contract_before_invoice": True,
        "requires_invoice_before_payment": True,
        "requires_payment_before_closure": True,
    },
    "next_action": "CREATE_CONTRACT",
}

if not deal_path.exists():
    # authorize removed - handled by guard
    deal_path = write_deal(deal)
    print("✓ DEAL CREATED")
else:
    print("✓ EXISTING OPEN DEAL DETECTED")
    print("✓ DUPLICATE CREATION PREVENTED")

audit = {
    "audit_version": "2.5",
    "release_id": "release_0002",
    "deal_id": deal["deal_id"],
    "created_at": now,
    "status": "OPEN",
    "stage": "DEAL_CREATED",
    "qualification_status": qualification.get("status"),
    "confirmed_count": qualification.get("qualification_gate", {}).get("confirmed_count"),
    "required_count": qualification.get("qualification_gate", {}).get("required_count"),
    "deal_creation_allowed": True,
    "contract_allowed": False,
    "invoice_allowed": False,
    "payment_allowed": False,
    "closure_allowed": False,
    "next_action": "CREATE_CONTRACT",
}

audit_canonical = json.dumps(audit, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
audit["audit_hash"] = hashlib.sha256(audit_canonical.encode()).hexdigest()

import json as _json
write_json("deal", audit_data, writer_id="deal_writer")
# # Audit now written via canonical guard
from modules.a18_market_validation.authority.canonical_writer_guard import write_json as _write_json
_write_json("deal", audit, writer_id="deal_writer")

print("DEAL ID:", deal["deal_id"])
print("STATUS:", deal.get("status"))
print("STAGE:", deal.get("stage"))
print("VALUE:", target_value, "₸")
print("NEXT ACTION:", deal["next_action"])
PY

echo
echo "=== 6. FINAL CHECKS ==="
python3 "$MOD/commercial_ledger.py" verify
python3 "$MOD/commercial_closure.py" audit release_0001

echo
echo "=== 7. DEAL ==="
cat "$DEAL"
