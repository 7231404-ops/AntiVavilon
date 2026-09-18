import json, os, hashlib
from pathlib import Path

BASE = Path.home() / "AntiVavilon"
RULES_PATH = BASE / "commercial/safety/safety_rules_v1.json"

class EvidenceGate:
    """
    SOURCE (safety_rules_v1.json) -> RULE (BOT-17..31) -> VERIFICATION -> DECISION
    vector 0+0=1, authority = SOURCE_DOCUMENT
    """
    def __init__(self):
        with open(RULES_PATH, "r", encoding="utf-8") as f:
            self.rules = json.load(f)
        self.rules_index = {r["rule_id"]: r for r in self.rules}

    def verify(self, action: dict) -> dict:
        """
        action = {"rule_id": "BOT-20.5", "measured": {"speed": 6}, "zone": "TS"}
        return {"decision": "RISK|BLOCK|ALLOW", "rule": ..., "evidence_required": [...]}
        """
        rule_id = action.get("rule_id")
        rule = self.rules_index.get(rule_id)
        if not rule:
            return {"decision": "BLOCK", "reason": f"rule {rule_id} not in SOURCE", "authority": "DENY"}

        # Проверка для BOT-20.5 speed <=5
        req = rule.get("requirement", {})
        if isinstance(req, dict) and req.get("parameter") == "speed":
            limit = req.get("value", 5)
            speed = action.get("measured", {}).get("speed", 0)
            if speed > limit:
                return {"decision": "RISK", "rule_id": rule_id, "violation": f"speed {speed} > {limit}", "authority": "SOURCE_DOCUMENT"}
        
        # Для EVIDENCE_GATE требуем hash seal
        if rule.get("type") == "EVIDENCE_GATE":
            return {"decision": "ALLOW", "rule_id": rule_id, "requires": ["hash_seal", "signature"], "authority": "SOURCE_DOCUMENT"}

        return {"decision": "ALLOW", "rule_id": rule_id, "authority": "SOURCE_DOCUMENT"}

if __name__ == "__main__":
    gate = EvidenceGate()
    print(f"[CORE v1.0] Loaded {len(gate.rules)} rules")
    print(gate.verify({"rule_id": "BOT-20.5", "measured": {"speed": 6}}))
    print(gate.verify({"rule_id": "BOT-20.5", "measured": {"speed": 4}}))
