import pytest
import hashlib
import json
from modules.weight_control.weight_operation import WeightOperation
from core.decision_evidence import DecisionStatus

def make_operation():
    op = WeightOperation(id="WO-001", vehicle_id="A123BC", operator_id="operator1")
    op.record_gross(1000.0, "2025-01-01T08:00:00Z")
    op.record_tare(200.0, "2025-01-01T09:00:00Z")
    return op

def test_cannot_attach_evidence_without_both_weights():
    op = WeightOperation(id="WO-002", vehicle_id="X", operator_id="op")
    op.record_gross(500.0, "2025-01-01T08:00:00Z")
    with pytest.raises(RuntimeError):
        op.build_evidence()

def test_full_cycle_confirmed():
    op = make_operation()
    op.attach_evidence()
    assert op.status == DecisionStatus.EVIDENCE_ATTACHED
    op.decide("Принять взвешивание как корректное")
    assert op.status == DecisionStatus.DECIDED
    op.act("Записать нетто в накладную")
    assert op.status == DecisionStatus.ACTIONED
    op.record_result()
    assert op.status == DecisionStatus.RESULT_RECORDED
    op.verify({"метод": "визуальная проверка"})
    assert op.status == DecisionStatus.VERIFIED
    result_hash = hashlib.sha256(json.dumps(op.decision.result, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    op.reproduce({"actor": "independent_actor", "result_hash": result_hash})
    assert op.status == DecisionStatus.REPRODUCED
    op.confirm()
    assert op.status == DecisionStatus.CONFIRMED

def test_verify_without_result_blocked():
    op = make_operation()
    op.attach_evidence()
    op.decide("Принять")
    op.act("Записать")
    # нет record_result
    with pytest.raises(RuntimeError):
        op.verify({"метод": "ручная"})
    assert op.status == DecisionStatus.UNVERIFIED

def test_reproduce_same_actor_blocked():
    op = make_operation()
    op.attach_evidence()
    op.decide("Принять")
    op.act("Записать")
    op.record_result()
    op.verify({"метод": "проверка"})
    with pytest.raises(RuntimeError):
        op.reproduce({"actor": "operator1", "result_hash": "..."})

def test_change_after_confirmed_blocked():
    op = make_operation()
    op.attach_evidence()
    op.decide("Принять")
    op.act("Записать")
    op.record_result()
    op.verify({"метод": "проверка"})
    result_hash = hashlib.sha256(json.dumps(op.decision.result, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    op.reproduce({"actor": "independent_actor", "result_hash": result_hash})
    op.confirm()
    with pytest.raises(RuntimeError):
        op.record_result({"net_weight": 999})
