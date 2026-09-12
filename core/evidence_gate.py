from .decision_evidence import Decision, Evidence

class EvidenceGate:
    @staticmethod
    def has_evidence(decision: Decision) -> bool:
        return bool(decision.evidence)

    @staticmethod
    def validate_hashes(decision: Decision) -> bool:
        for ev in decision.evidence:
            expected = ev.sha256
            actual = Evidence.compute_hash(ev.payload)
            if expected != actual:
                return False
        return True
