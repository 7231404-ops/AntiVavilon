"""
A18 CORE — RELEASE VERIFICATION v1.0

Canonical chain:

CLAIM
 -> EVIDENCE
 -> DECISION
 -> ACTION
 -> RESULT
 -> VERIFICATION
 -> INDEPENDENT REPRODUCTION
 -> CONFIRMED

This script is intentionally independent from pytest.
It executes the canonical path directly and produces
a deterministic release report with SHA-256 fingerprint.
"""

from __future__ import annotations




import hashlib
import json
from datetime import datetime, timezone

from pathlib import Path
import sys

# Project root bootstrap for direct execution.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.decision_evidence import Decision, DecisionStatus, Evidence
from core.evidence_gate import EvidenceGate
from core.verification_gate import VerificationGate
from core.reproducibility_gate import ReproducibilityGate


REPORT_DIR = ROOT / "release_reports"
REPORT_DIR.mkdir(exist_ok=True)


def result_hash(result: dict) -> str:
    canonical = json.dumps(
        result,
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def canonical_evidence() -> Evidence:
    payload = {
        "protocol": "A18 CORE",
        "test": "canonical release verification",
        "value": "PASS",
    }

    return Evidence(
        id="release_evidence_001",
        source="A18_CORE_RELEASE_VERIFY",
        timestamp="2026-08-17T00:00:00+00:00",
        payload=payload,
        sha256=Evidence.compute_hash(payload),
    )


def main() -> int:
    started = datetime.now(timezone.utc).isoformat()

    decision = Decision(
        id="A18_CORE_RELEASE_001",
        claim="A18 CORE canonical decision/evidence protocol is reproducible",
        owner="release_operator",
    )

    checks = {}

    # --------------------------------------------------------
    # 1. EVIDENCE
    # --------------------------------------------------------

    evidence = canonical_evidence()
    decision.attach_evidence(evidence)

    checks["evidence_present"] = EvidenceGate.has_evidence(decision)
    checks["evidence_hash_valid"] = EvidenceGate.validate_hashes(decision)

    # --------------------------------------------------------
    # 2. DECISION
    # --------------------------------------------------------

    decision.decide(
        "Canonical evidence supports the controlled release verification."
    )

    checks["decision"] = decision.status == DecisionStatus.DECIDED

    # --------------------------------------------------------
    # 3. ACTION
    # --------------------------------------------------------

    decision.act(
        "Execute canonical A18 CORE release verification."
    )

    checks["action"] = decision.status == DecisionStatus.ACTIONED

    # --------------------------------------------------------
    # 4. RESULT
    # --------------------------------------------------------

    result = {
        "protocol": "A18 CORE",
        "verification": "canonical",
        "outcome": "success",
    }

    decision.record_result(result)

    checks["result_recorded"] = (
        decision.status == DecisionStatus.RESULT_RECORDED
    )

    original_result_hash = result_hash(result)

    # --------------------------------------------------------
    # 5. VERIFICATION
    # --------------------------------------------------------

    # Capture result-gate state BEFORE verification changes
    # RESULT_RECORDED -> VERIFIED.
    result_gate_before_verification = (
        VerificationGate.has_result(decision)
    )

    decision.verify(
        {
            "verifier": "A18_CORE_RELEASE_VERIFIER",
            "status": "PASSED",
        }
    )

    checks["verification"] = (
        result_gate_before_verification
        and decision.status == DecisionStatus.VERIFIED
        and VerificationGate.has_verification(decision)
    )

    # --------------------------------------------------------
    # 6. INDEPENDENT REPRODUCTION
    # --------------------------------------------------------

    decision.reproduce(
        {
            "actor": "A18_CORE_INDEPENDENT_REPRODUCER",
            "result_hash": original_result_hash,
        }
    )

    checks["reproducibility"] = (
        decision.status == DecisionStatus.REPRODUCED
        and ReproducibilityGate.is_independent(decision)
        and ReproducibilityGate.result_matches(decision)
    )

    # --------------------------------------------------------
    # 7. FINAL CONFIRMATION
    # --------------------------------------------------------

    decision.confirm()

    checks["confirmation"] = (
        decision.status == DecisionStatus.CONFIRMED
    )

    all_pass = all(checks.values())

    finished = datetime.now(timezone.utc).isoformat()

    report = {
        "protocol": "A18 CORE — Decision & Evidence Protocol v1.0",
        "release_gate": "A18 CORE RELEASE VERIFICATION v1.0",
        "started_at": started,
        "finished_at": finished,
        "decision_id": decision.id,
        "claim": decision.claim,
        "owner": decision.owner,
        "final_status": decision.status.value,
        "checks": checks,
        "result_hash": original_result_hash,
        "history": decision.history,
        "release_gate": "PASS" if all_pass else "FAIL",
    }

    canonical_report = json.dumps(
        report,
        sort_keys=True,
        ensure_ascii=False,
        indent=2,
    )

    fingerprint = hashlib.sha256(
        canonical_report.encode("utf-8")
    ).hexdigest()

    report["release_fingerprint_sha256"] = fingerprint

    report_path = REPORT_DIR / "A18_CORE_RELEASE_VERIFY.json"

    report_path.write_text(
        json.dumps(
            report,
            sort_keys=True,
            ensure_ascii=False,
            indent=2,
        ) + "\n",
        encoding="utf-8",
    )

    print()
    print("A18 CORE RELEASE VERIFY")
    print("=======================")
    print(
        "Evidence Gate       :",
        "PASS" if checks["evidence_present"] and checks["evidence_hash_valid"] else "FAIL",
    )
    print(
        "Decision            :",
        "PASS" if checks["decision"] else "FAIL",
    )
    print(
        "Action              :",
        "PASS" if checks["action"] else "FAIL",
    )
    print(
        "Result              :",
        "PASS" if checks["result_recorded"] else "FAIL",
    )
    print(
        "Verification Gate   :",
        "PASS" if checks["verification"] else "FAIL",
    )
    print(
        "Reproducibility     :",
        "PASS" if checks["reproducibility"] else "FAIL",
    )
    print(
        "Confirmation        :",
        "PASS" if checks["confirmation"] else "FAIL",
    )
    print("--------------------------------")
    print("Final Status        :", decision.status.value)
    print("Release Gate        :", "PASS" if all_pass else "FAIL")
    print("Fingerprint SHA-256 :", fingerprint)
    print("Report              :", report_path)
    print()

    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
