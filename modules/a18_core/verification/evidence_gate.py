import json, os, hashlib
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
RULES_PATH = BASE / "commercial/safety/safety_rules_v1.json"
MANIFEST_PATH = BASE / "docs/leads/mustang_day1_manifest.sha256"

class EvidenceGate:
    """
    SOURCE (safety_rules_v1.json) -> RULE (BOT-17..31) -> VERIFICATION -> DECISION
    vector 0+0=1, authority = SOURCE_DOCUMENT
    """
    def __init__(self):
        with open(RULES_PATH, "r", encoding="utf-8") as f:
            self.rules = json.load(f)
        self.rules_index = {r["rule_id"]: r for r in self.rules}

    def _verify_manifest_seal(self) -> bool:
        """Сверка фактического SHA-256 файла правил с эталоном из манифеста"""
        if not MANIFEST_PATH.exists() or not RULES_PATH.exists():
            return False
        
        # Считаем текущий хэш
        with open(RULES_PATH, "rb") as f:
            current_hash = hashlib.sha256(f.read()).hexdigest()
            
        # Ищем совпадение в манифесте
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if "commercial/safety/safety_rules_v1.json" in line:
                    expected_hash = line.strip().split()[0]
                    return current_hash == expected_hash
        return False

    def verify(self, action: dict) -> dict:
        rule_id = action.get("rule_id")
        rule = self.rules_index.get(rule_id)
        if not rule:
            return {"decision": "BLOCK", "reason": f"rule {rule_id} not in SOURCE", "authority": "DENY"}

        # Проверка скоростных ограничений BOT-20.5
        req = rule.get("requirement", {})
        if isinstance(req, dict) and req.get("parameter") == "speed":
            limit = req.get("value", 5)
            speed = action.get("measured", {}).get("speed", 0)
            if speed > limit:
                return {"decision": "RISK", "rule_id": rule_id, "violation": f"speed {speed} > {limit}", "authority": "SOURCE_DOCUMENT"}
        
        # Строгая верификация хэш-пломбы для BOT-30.1
        if rule_id == "BOT-30.1":
            if not self._verify_manifest_seal():
                return {
                    "decision": "BLOCK",
                    "rule_id": rule_id,
                    "reason": "HASH_SEAL_MISMATCH",
                    "authority": "SOURCE_DOCUMENT"
                }
            return {
                "decision": "ALLOW",
                "rule_id": rule_id,
                "seal": "VERIFIED",
                "authority": "SOURCE_DOCUMENT"
            }

        return {"decision": "ALLOW", "rule_id": rule_id, "authority": "SOURCE_DOCUMENT"}

if __name__ == "__main__":
    gate = EvidenceGate()
    print(f"[CORE v1.0] Loaded {len(gate.rules)} rules")
    print("Test BOT-30.1 seal:", gate.verify({"rule_id": "BOT-30.1"}))
