"""
A18 CORE — CANONICAL RELEASE GATE v1.0

Canonical protocol:

CLAIM
  -> EVIDENCE
  -> DECISION
  -> ACTION
  -> RESULT
  -> VERIFICATION
  -> INDEPENDENT REPRODUCTION
  -> CONFIRMED

Physical rule:

NO EVIDENCE
    -> NO VERIFICATION
    -> NO REPRODUCTION
    -> NO CONFIRMED RESULT
"""

import hashlib
import json
import pytest

from core.decision_evidence import (
    Decision,
    DecisionStatus,
    Evidence,
)
from core.evidence_gate import EvidenceGate
from core.verification_gate import VerificationGate
from core.reproducibility_gate import ReproducibilityGate


def make_evidence(payload=None):
    if payload is None:
        payload = {
            "test": "A18 CORE release gate",
            "value": "evidence",
        }

    return Evidence(
        id="evidence_001",
        source="test",
        timestamp="2026-08-17T00:00:00+00:00",
        payload=payload,
        sha256=Evidence.compute_hash(payload),
    )


def make_decision():
    return Decision(
        id="release_gate_001",
        claim="A18 test decision",
        owner="original_operator",
    )


def prepare_decision():
    d = make_decision()

    d.attach_evidence(make_evidence())

    d.decide(
        "Evidence supports the controlled test decision"
    )

    d.act(
        "Execute controlled test action"
    )

    d.record_result({
        "result": "success",
        "value": 42,
    })

    return d


def result_hash(result):
    return hashlib.sha256(
        json.dumps(
            result,
            sort_keys=True,
            ensure_ascii=False,
        ).encode()
    ).hexdigest()


# ============================================================
# EVIDENCE GATE
# ============================================================

def test_decision_cannot_be_made_without_evidence():
    d = make_decision()

    with pytest.raises(RuntimeError):
        d.decide("illegal decision")

    assert d.status == DecisionStatus.CLAIMED


def test_evidence_gate_accepts_valid_hash():
    d = make_decision()

    d.attach_evidence(make_evidence())

    assert EvidenceGate.has_evidence(d) is True
    assert EvidenceGate.validate_hashes(d) is True


def test_tampered_evidence_fails_hash_validation():
    d = make_decision()

    evidence = make_evidence()

    d.attach_evidence(evidence)

    evidence.payload["tampered"] = True

    assert EvidenceGate.validate_hashes(d) is False


# ============================================================
# DECISION / ACTION / RESULT
# ============================================================

def test_action_without_decision_is_forbidden():
    d = make_decision()

    with pytest.raises(RuntimeError):
        d.act("illegal action")


def test_result_without_action_is_forbidden():
    d = make_decision()

    with pytest.raises(RuntimeError):
        d.record_result({"result": "illegal"})


def test_canonical_pre_verification_state():
    d = prepare_decision()

    assert d.status == DecisionStatus.RESULT_RECORDED
    assert EvidenceGate.has_evidence(d)
    assert VerificationGate.has_result(d)
    assert VerificationGate.has_verification(d) is False
    assert ReproducibilityGate.is_independent(d) is False


# ============================================================
# VERIFICATION GATE
# ============================================================

def test_verification_without_result_is_forbidden():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("valid decision")

    with pytest.raises(RuntimeError):
        d.verify({"verifier": "independent_verifier"})

    assert d.status == DecisionStatus.UNVERIFIED


def test_verification_requires_recorded_result():
    d = prepare_decision()

    d.verify({
        "verifier": "independent_verifier",
        "status": "PASSED",
    })

    assert d.status == DecisionStatus.VERIFIED
    assert VerificationGate.has_verification(d) is True


# ============================================================
# REPRODUCIBILITY GATE
# ============================================================

def test_reproduction_before_verification_is_forbidden():
    d = prepare_decision()

    with pytest.raises(RuntimeError):
        d.reproduce({
            "actor": "independent_reproducer",
            "result_hash": result_hash(d.result),
        })

    assert d.status == DecisionStatus.RESULT_RECORDED


def test_same_actor_cannot_reproduce():
    d = prepare_decision()

    d.verify({
        "verifier": "independent_verifier",
        "status": "PASSED",
    })

    with pytest.raises(RuntimeError):
        d.reproduce({
            "actor": d.owner,
            "result_hash": result_hash(d.result),
        })

    assert d.status == DecisionStatus.VERIFIED


def test_wrong_result_hash_fails_reproduction():
    d = prepare_decision()

    d.verify({
        "verifier": "independent_verifier",
        "status": "PASSED",
    })

    with pytest.raises(RuntimeError):
        d.reproduce({
            "actor": "independent_reproducer",
            "result_hash": "WRONG_HASH",
        })

    assert d.status == DecisionStatus.VERIFIED


def test_valid_independent_reproduction_passes():
    d = prepare_decision()

    d.verify({
        "verifier": "independent_verifier",
        "status": "PASSED",
    })

    d.reproduce({
        "actor": "independent_reproducer",
        "result_hash": result_hash(d.result),
    })

    assert d.status == DecisionStatus.REPRODUCED
    assert ReproducibilityGate.is_independent(d) is True
    assert ReproducibilityGate.result_matches(d) is True


# ============================================================
# CONFIRMATION GATE
# ============================================================

def test_confirm_without_evidence_is_forbidden():
    d = make_decision()

    with pytest.raises(RuntimeError):
        d.confirm()


def test_confirm_without_verification_is_forbidden():
    d = prepare_decision()

    with pytest.raises(RuntimeError):
        d.confirm()

    assert d.status == DecisionStatus.RESULT_RECORDED


def test_confirm_without_reproduction_is_forbidden():
    d = prepare_decision()

    d.verify({
        "verifier": "independent_verifier",
        "status": "PASSED",
    })

    with pytest.raises(RuntimeError):
        d.confirm()

    assert d.status == DecisionStatus.VERIFIED


def test_full_canonical_path_reaches_confirmed():
    d = prepare_decision()

    d.verify({
        "verifier": "independent_verifier",
        "status": "PASSED",
    })

    d.reproduce({
        "actor": "independent_reproducer",
        "result_hash": result_hash(d.result),
    })

    d.confirm()

    assert d.status == DecisionStatus.CONFIRMED


# ============================================================
# TERMINAL STATE PROTECTION
# ============================================================

def test_confirmed_decision_cannot_be_modified():
    d = prepare_decision()

    d.verify({
        "verifier": "independent_verifier",
        "status": "PASSED",
    })

    d.reproduce({
        "actor": "independent_reproducer",
        "result_hash": result_hash(d.result),
    })

    d.confirm()

    assert d.status == DecisionStatus.CONFIRMED

    with pytest.raises(RuntimeError):
        d.act("attempted modification")


def test_reopen_is_required_for_terminal_decision():
    d = prepare_decision()

    d.verify({
        "verifier": "independent_verifier",
        "status": "PASSED",
    })

    d.reproduce({
        "actor": "independent_reproducer",
        "result_hash": result_hash(d.result),
    })

    d.confirm()

    with pytest.raises(RuntimeError):
        d.record_result({"result": "changed"})

    d.reopen("controlled test reopen")

    assert d.status == DecisionStatus.CLAIMED
