import pytest
import hashlib
import json
from core.decision_evidence import Decision, Evidence, DecisionStatus

def make_decision():
    return Decision(id="D1", claim="Баланс ГСМ сходится", owner="operator1")

def make_evidence():
    payload = {"документ": "накладная №123", "вес": 1000}
    return Evidence(
        id="E1",
        source="весовая",
        timestamp="2025-01-01T12:00:00Z",
        payload=payload,
        sha256=Evidence.compute_hash(payload)
    )

def test_decision_without_evidence_should_be_blocked():
    d = make_decision()
    with pytest.raises(RuntimeError):
        d.decide("решение")

def test_decision_with_evidence_can_decide():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("принять данные")
    assert d.status == DecisionStatus.DECIDED

def test_verify_without_result_blocked():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("принять")
    d.act("провести сверку")
    with pytest.raises(RuntimeError):
        d.verify({"метод": "ручная"})
    assert d.status == DecisionStatus.UNVERIFIED

def test_verify_with_result_success():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("принять")
    d.act("выполнить")
    d.record_result({"факт": "данные записаны"})
    d.verify({"метод": "независимая проверка"})
    assert d.status == DecisionStatus.VERIFIED

def test_reproduce_without_verify_blocked():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("принять")
    d.act("выполнить")
    d.record_result({"факт": "данные"})
    with pytest.raises(RuntimeError):
        d.reproduce({"actor": "independent", "result_hash": "..."})

def test_reproduce_same_actor_blocked():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("принять")
    d.act("выполнить")
    d.record_result({"факт": "данные"})
    d.verify({"метод": "проверка"})
    with pytest.raises(RuntimeError):
        d.reproduce({"actor": d.owner, "result_hash": "..."})

def test_independent_reproduction_success():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("принять")
    d.act("выполнить")
    d.record_result({"факт": "данные"})
    d.verify({"метод": "проверка"})
    result_hash = hashlib.sha256(json.dumps(d.result, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    d.reproduce({"actor": "independent_actor", "result_hash": result_hash})
    assert d.status == DecisionStatus.REPRODUCED

def test_confirm_without_evidence_blocked():
    d = make_decision()
    with pytest.raises(RuntimeError):
        d.confirm()

def test_confirm_without_verification_blocked():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("принять")
    d.act("выполнить")
    d.record_result({"факт": "данные"})
    with pytest.raises(RuntimeError):
        d.confirm()

def test_confirm_without_reproduction_blocked():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("принять")
    d.act("выполнить")
    d.record_result({"факт": "данные"})
    d.verify({"метод": "проверка"})
    with pytest.raises(RuntimeError):
        d.confirm()

def test_all_gates_pass_confirmed():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("принять")
    d.act("выполнить")
    d.record_result({"факт": "данные"})
    d.verify({"метод": "проверка"})
    result_hash = hashlib.sha256(json.dumps(d.result, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    d.reproduce({"actor": "independent_actor", "result_hash": result_hash})
    d.confirm()
    assert d.status == DecisionStatus.CONFIRMED

def test_change_after_confirmed_blocked():
    d = make_decision()
    d.attach_evidence(make_evidence())
    d.decide("принять")
    d.act("выполнить")
    d.record_result({"факт": "данные"})
    d.verify({"метод": "проверка"})
    result_hash = hashlib.sha256(json.dumps(d.result, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    d.reproduce({"actor": "independent_actor", "result_hash": result_hash})
    d.confirm()
    with pytest.raises(RuntimeError):
        d.record_result({"другое": "данные"})
