from .decision_evidence import Decision
import hashlib
import json

class ReproducibilityGate:
    @staticmethod
    def is_independent(decision: Decision) -> bool:
        if decision.reproduction is None:
            return False
        return decision.reproduction.get("actor") != decision.owner

    @staticmethod
    def result_matches(decision: Decision) -> bool:
        if decision.reproduction is None:
            return False
        original_hash = hashlib.sha256(json.dumps(decision.result, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        return decision.reproduction.get("result_hash") == original_hash
