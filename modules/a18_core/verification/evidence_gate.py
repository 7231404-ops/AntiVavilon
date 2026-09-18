import json, os, hashlib, hmac, time
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
RULES_PATH = BASE / "commercial/safety/safety_rules_v1.json"
MANIFEST_PATH = BASE / "docs/leads/mustang_day1_manifest.sha256"
KEY_PATH = BASE / "modules/a18_market_validation/authority/keys/secret_key.bin"
SNAPSHOT_DIR = BASE / "data/snapshots"

class EvidenceGate:
    """
    SOURCE -> RULE (BOT-30.1, BOT-30.2, BOT-30.3) -> VERIFICATION -> DECISION
    vector 0+0=1, authority = SOURCE_DOCUMENT
    """
    def __init__(self):
        with open(RULES_PATH, "r", encoding="utf-8") as f:
            self.rules = json.load(f)
        self.rules_index = {r["rule_id"]: r for r in self.rules}
        SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)

    def _verify_manifest_seal(self) -> bool:
        if not MANIFEST_PATH.exists() or not RULES_PATH.exists():
            return False
        with open(RULES_PATH, "rb") as f:
            current_hash = hashlib.sha256(f.read()).hexdigest()
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if "commercial/safety/safety_rules_v1.json" in line:
                    return current_hash == line.strip().split()[0]
        return False

    def generate_operator_signature(self, payload: str) -> str:
        if not KEY_PATH.exists():
            return ""
        with open(KEY_PATH, "rb") as k:
            key = k.read()
        return hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()

    def _verify_signature(self, payload: str, sig: str) -> bool:
        expected = self.generate_operator_signature(payload)
        return hmac.compare_digest(expected, sig) if expected else False

    def archive_snapshot(self, order_code: str, data: dict) -> str:
        snapshot = {
            "order_code": order_code,
            "timestamp": time.time(),
            "manifest_seal": self._verify_manifest_seal(),
            "payload": data
        }
        raw = json.dumps(snapshot, sort_keys=True)
        snap_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
        snap_file = SNAPSHOT_DIR / f"snap_{order_code}_{snap_hash}.json"
        with open(snap_file, "w", encoding="utf-8") as f:
            f.write(raw)
        os.chmod(snap_file, 0o600)
        return str(snap_file)

    def verify(self, action: dict) -> dict:
        rule_id = action.get("rule_id")
        rule = self.rules_index.get(rule_id)
        if not rule:
            return {"decision": "BLOCK", "reason": f"rule {rule_id} not in SOURCE", "authority": "DENY"}

        # BOT-30.1: Hash Seal
        if rule_id == "BOT-30.1":
            if not self._verify_manifest_seal():
                return {"decision": "BLOCK", "rule_id": rule_id, "reason": "HASH_SEAL_MISMATCH"}
            return {"decision": "ALLOW", "rule_id": rule_id, "seal": "VERIFIED"}

        # BOT-30.2: Operator Token Signature Match
        if rule_id == "BOT-30.2":
            payload = action.get("payload", "")
            sig = action.get("signature", "")
            if not self._verify_signature(payload, sig):
                return {"decision": "BLOCK", "rule_id": rule_id, "reason": "INVALID_OPERATOR_SIGNATURE"}
            return {"decision": "ALLOW", "rule_id": rule_id, "signature": "VERIFIED"}

        # BOT-30.3: Telemetry Snapshot Archive
        if rule_id == "BOT-30.3":
            order_code = action.get("order_code", "UNKNOWN")
            snap_path = self.archive_snapshot(order_code, action.get("snapshot_data", {}))
            return {"decision": "ALLOW", "rule_id": rule_id, "snapshot": snap_path}

        return {"decision": "ALLOW", "rule_id": rule_id, "authority": "SOURCE_DOCUMENT"}

if __name__ == "__main__":
    gate = EvidenceGate()
    print(f"[CORE v1.0] Rules loaded: {len(gate.rules)}")
    # Тест BOT-30.1
    print("BOT-30.1:", gate.verify({"rule_id": "BOT-30.1"}))
    # Тест BOT-30.2
    test_sig = gate.generate_operator_signature("TEST_ORDER")
    print("BOT-30.2:", gate.verify({"rule_id": "BOT-30.2", "payload": "TEST_ORDER", "signature": test_sig}))
    # Тест BOT-30.3
    print("BOT-30.3:", gate.verify({"rule_id": "BOT-30.3", "order_code": "TEST_ORDER", "snapshot_data": {"amount": 5000}}))
