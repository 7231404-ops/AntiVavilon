import hashlib
import json
import pytest

from core.decision_evidence import Decision, DecisionStatus, Evidence


def make_verified_decision():
    ev = Evidence(
        id="EV-REG-001",
        source="regression-test",
        timestamp="2026-09-15T00:00:00Z",
        payload={"speed": 4.0, "unit": "km/h"},
        sha256=Evidence.compute_hash(
            {"speed": 4.0, "unit": "km/h"}
        ),
    )

    d = Decision(
        id="DEC-REG-001",
        claim="Regression lifecycle",
        owner="Owner",
    )

    d.attach_evidence(ev)
    d.decide("ALLOW")
    d.act("Execute")
    d.record_result({"status": "OK", "value": 42})
    d.verify({"verified_by": "Verifier-01"})

    assert d.status == DecisionStatus.VERIFIED
    return d


def result_hash(d):
    return hashlib.sha256(
        json.dumps(
            d.result,
            sort_keys=True,
            ensure_ascii=False
        ).encode()
    ).hexdigest()


def make_decision():
    d = make_verified_decision()

    d.reproduce({
        "actor": "Verifier-02",
        "result_hash": result_hash(d),
    })

    return d


def test_full_lifecycle_reaches_confirmed():
    d = make_decision()

    d.confirm()

    assert d.status == DecisionStatus.CONFIRMED
    assert [x[1] for x in d.history] == [
        "EVIDENCE_ATTACHED",
        "DECIDED",
        "ACTIONED",
        "RESULT_RECORDED",
        "VERIFIED",
        "REPRODUCED",
        "CONFIRMED",
    ]


def test_verify_without_result_is_blocked():
    d = Decision(
        id="DEC-REG-002",
        claim="No result",
        owner="Owner",
    )

    with pytest.raises(
        RuntimeError,
        match="PHYSICAL BAN: verification requires recorded result"
    ):
        d.verify({"verified_by": "Verifier"})


def test_reproduction_same_owner_is_blocked():
    d = make_verified_decision()

    with pytest.raises(
        RuntimeError,
        match="reproduction must be independent"
    ):
        d.reproduce({
            "actor": "Owner",
            "result_hash": result_hash(d),
        })


def test_reproduction_without_hash_is_blocked():
    d = make_verified_decision()

    with pytest.raises(
        RuntimeError,
        match="reproduction payload must contain result_hash"
    ):
        d.reproduce({
            "actor": "Verifier-02",
        })


def test_wrong_reproduction_hash_is_blocked():
    d = make_verified_decision()

    with pytest.raises(
        RuntimeError,
        match="reproduction result does not match original result hash"
    ):
        d.reproduce({
            "actor": "Verifier-02",
            "result_hash": "0" * 64,
        })


def test_confirm_without_reproduction_is_blocked():
    d = make_verified_decision()

    with pytest.raises(
        RuntimeError,
        match="confirm requires REPRODUCED state"
    ):
        d.confirm()


def test_confirmed_decision_is_immutable():
    d = make_decision()
    d.confirm()

    with pytest.raises(
        RuntimeError,
        match="decision is in terminal state CONFIRMED"
    ):
        d.act("Illegal mutation")
