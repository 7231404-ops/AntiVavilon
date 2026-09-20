# ~/AntiVavilon/a18_lysenko/gate.py GOLD FINAL v5.5 G5-FIXED
from dataclasses import dataclass, field
from typing import List, Dict, Any
from datetime import datetime
import hashlib, os

@dataclass
class GateCheck:
    gate_id: str; name: str; passed: bool; score: float; reason: str; meta: Dict[str, Any] = field(default_factory=dict)
@dataclass
class GateResult:
    evidence_id: str; passed: bool; total_score: float; checks: List[GateCheck]; verdict: str
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    def to_dict(self):
        return {"evidence_id": self.evidence_id, "passed": self.passed, "total_score": self.total_score, "verdict": self.verdict, "timestamp": self.timestamp, "checks": [c.__dict__ for c in self.checks]}

class EvidenceGate:
    def __init__(self, db_path: str = "~/AntiVavilon/data/a18lysenkomvp.db"):
        self.db_path = os.path.expanduser(db_path)
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    def g1_schema(self, ev: Dict) -> GateCheck:
        required = ["id", "type", "created_at", "source", "payload_hash"]
        missing = [k for k in required if k not in ev]
        if missing: return GateCheck("G1", "Schema Completeness", False, 0.0, f"Missing fields: {missing}")
        return GateCheck("G1", "Schema Completeness", True, 1.0, "OK")
    def g2_integrity(self, ev: Dict) -> GateCheck:
        payload = ev.get("payload", "")
        if isinstance(payload, str): payload = payload.encode()
        calc_hash = hashlib.sha256(payload).hexdigest()
        expected = ev.get("payload_hash")
        if not expected: return GateCheck("G2", "Integrity Hash", False, 0.0, "No payload_hash")
        if calc_hash!= expected: return GateCheck("G2", "Integrity Hash", False, 0.0, f"Hash mismatch: {calc_hash}!= {expected}", {"calc": calc_hash})
        return GateCheck("G2", "Integrity Hash", True, 1.0, "Hash OK", {"calc": calc_hash})
    def g3_timestamp(self, ev: Dict) -> GateCheck:
        try:
            created = datetime.fromisoformat(ev["created_at"].replace("Z", ""))
            now = datetime.utcnow()
            if (created - now).total_seconds() > 3600: return GateCheck("G3", "Timestamp Coherence", False, 0.0, f"Future timestamp >1h: {ev['created_at']}")
            if (now - created).days > 365*5: return GateCheck("G3", "Timestamp Coherence", False, 0.3, "Too old >5 years")
            return GateCheck("G3", "Timestamp Coherence", True, 1.0, "OK")
        except Exception as e: return GateCheck("G3", "Timestamp Coherence", False, 0.0, f"Bad timestamp: {e}")
    def g4_source(self, ev: Dict) -> GateCheck:
        trust = ev.get("source", {}).get("trust_level", 0)
        if trust < 30: return GateCheck("G4", "Source Authenticity", False, trust/100, f"Low trust: {trust}")
        return GateCheck("G4", "Source Authenticity", True, trust/100, f"Trust {trust}")
    def g5_duplicate(self, ev: Dict) -> GateCheck:
        try:
            import sqlite3
            if not os.path.exists(self.db_path): return GateCheck("G5", "Anti-Duplicate", True, 1.0, "No DB yet - first run")
            conn = sqlite3.connect(self.db_path)
            cur = conn.cursor()
            cur.execute("SELECT id FROM evidence WHERE payload_hash =?", (ev["payload_hash"],))
            row = cur.fetchone()
            conn.close()
            # FIX v5.5: любой существующий хеш = дубликат, даже с тем же id (для quick endpoint)
            if row:
                return GateCheck("G5", "Anti-Duplicate", False, 0.0, f"Duplicate of {row[0]} - hash {ev['payload_hash'][:12]} already exists")
            return GateCheck("G5", "Anti-Duplicate", True, 1.0, "Unique")
        except Exception as e:
            return GateCheck("G5", "Anti-Duplicate", True, 0.8, f"DB check soft-pass: {e}")
    def g6_custody(self, ev: Dict) -> GateCheck:
        chain = ev.get("chain_of_custody", [])
        if not chain: return GateCheck("G6", "Chain of Custody", False, 0.0, "Empty chain")
        return GateCheck("G6", "Chain of Custody", True, 1.0, f"Chain len {len(chain)}")
    def g7_crossref(self, ev: Dict) -> GateCheck:
        refs = ev.get("cross_refs", [])
        if not refs: return GateCheck("G7", "Cross-Reference", True, 0.6, "No cross-refs")
        return GateCheck("G7", "Cross-Reference", True, 1.0, f"{len(refs)} refs")
    def g8_plausibility(self, ev: Dict) -> GateCheck:
        flags = ev.get("plausibility_flags", [])
        if flags: return GateCheck("G8", "Plausibility", False, 0.2, f"Flags: {flags}")
        return GateCheck("G8", "Plausibility", True, 1.0, "OK")
    def g9_verification_level(self, ev: Dict) -> GateCheck:
        level = ev.get("verification_level", 0)
        if level < 1: return GateCheck("G9", "Verification Level", False, 0.0, "Not verified")
        return GateCheck("G9", "Verification Level", True, level/3.0, f"Level {level}")
    def g10_corroboration(self, ev: Dict) -> GateCheck:
        corroborators = ev.get("corroborated_by", [])
        if len(corroborators) >= 2: return GateCheck("G10", "Corroboration", True, 1.0, f"Corroborated by {len(corroborators)}")
        if len(corroborators) == 1: return GateCheck("G10", "Corroboration", True, 0.7, "Single corroboration")
        return GateCheck("G10", "Corroboration", True, 0.4, "No corroboration")
    def g11_legal(self, ev: Dict) -> GateCheck:
        if ev.get("legally_admissible") is False: return GateCheck("G11", "Legal Admissibility", False, 0.0, "Marked inadmissible")
        return GateCheck("G11", "Legal Admissibility", True, 1.0, "OK")
    def g12_final(self, checks: List[GateCheck]) -> GateCheck:
        critical = ["G1", "G2", "G5", "G11"]
        for c in checks:
            if c.gate_id in critical and not c.passed: return GateCheck("G12", "Final Risk Aggregator", False, 0.0, f"CRITICAL FAIL at {c.gate_id}: {c.reason}")
        avg_score = sum(c.score for c in checks) / len(checks) if checks else 0
        if avg_score < 0.7: return GateCheck("G12", "Final Risk Aggregator", False, avg_score, f"Low avg score {avg_score:.2f}")
        return GateCheck("G12", "Final Risk Aggregator", True, avg_score, f"Aggregated score {avg_score:.2f}")
    def run(self, evidence: Dict) -> GateResult:
        checks = []
        checks.append(self.g1_schema(evidence))
        if not checks[-1].passed:
            checks.append(self.g12_final(checks))
            return GateResult(evidence.get("id", "unknown"), False, 0.0, checks, "REJECTED")
        checks.append(self.g2_integrity(evidence))
        checks.append(self.g3_timestamp(evidence))
        checks.append(self.g4_source(evidence))
        checks.append(self.g5_duplicate(evidence))
        checks.append(self.g6_custody(evidence))
        checks.append(self.g7_crossref(evidence))
        checks.append(self.g8_plausibility(evidence))
        checks.append(self.g9_verification_level(evidence))
        checks.append(self.g10_corroboration(evidence))
        checks.append(self.g11_legal(evidence))
        final = self.g12_final(checks)
        checks.append(final)
        total_score = final.score
        if not final.passed: verdict = "REJECTED"
        elif total_score < 0.85: verdict = "NEEDS_REVIEW"
        else: verdict = "ACCEPTED"
        return GateResult(evidence.get("id", "unknown"), final.passed and verdict!= "REJECTED", total_score, checks, verdict)
