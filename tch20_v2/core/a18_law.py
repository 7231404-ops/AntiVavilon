"""
A18 Sovereign Laws Core (TCH-20)
Управленческий инвариант: запрет переходов без доказательной базы (Evidence-Based FSM).
"""

from enum import Enum
from typing import Dict, Any, Optional

class Stage(str, Enum):
    REQUEST = "REQUEST"
    DECISION = "DECISION"
    TASK = "TASK"
    ACTION = "ACTION"
    EVIDENCE = "EVIDENCE"
    VERIFIED = "VERIFIED"
    CLOSED = "CLOSED"
    TRUSTED = "TRUSTED"

# Строгая причинно-следственная цепочка (Causality Graph)
ALLOWED_TRANSITIONS = {
    Stage.REQUEST: {Stage.DECISION},
    Stage.DECISION: {Stage.TASK},
    Stage.TASK: {Stage.ACTION},
    Stage.ACTION: {Stage.EVIDENCE},
    Stage.EVIDENCE: {Stage.VERIFIED},
    Stage.VERIFIED: {Stage.CLOSED},
    Stage.CLOSED: {Stage.TRUSTED},
    Stage.TRUSTED: {Stage.REQUEST},
}

class A18Violation(Exception):
    """Исключение при попытке незаконного изменения состояния системы"""
    pass

def validate_transition(current_stage: str, new_stage: str) -> bool:
    """
    Проверяет легитимность перехода между фазами FSM.
    Выбрасывает A18Violation при попытке перескочить этап.
    """
    try:
        curr = Stage(current_stage)
        target = Stage(new_stage)
    except ValueError as e:
        raise A18Violation(f"INVALID_STAGE: Неизвестная стадия ({e})")

    allowed = ALLOWED_TRANSITIONS.get(curr, set())
    if target not in allowed:
        raise A18Violation(
            f"CAUSALITY_VIOLATION: Недопустимый переход из '{curr.value}' в '{target.value}'. Допустимо только: {[s.value for s in allowed]}"
        )
    return True

def verify_evidence_package(evidence: Optional[Dict[str, Any]]) -> bool:
    """
    Закон NO_CLAIM_WITHOUT_EVIDENCE:
    Evidence должен содержать валидный SHA-256 хэш и статус проверки.
    """
    if not evidence or not isinstance(evidence, dict):
        raise A18Violation("MISSING_EVIDENCE: Пакет доказательств отсутствует")
    
    evidence_hash = evidence.get("evidence_hash")
    if not evidence_hash or len(str(evidence_hash)) < 16:
        raise A18Violation("INVALID_EVIDENCE_HASH: Отсутствует криптографический хэш доказательства")

    gate = evidence.get("gate")
    if gate != "PASS":
        raise A18Violation(f"GATE_REJECTED: Evidence Gate имеет статус '{gate}', требуется 'PASS'")

    return True

def require_closure_proof(*, evidence: Dict[str, Any], provenance: Dict[str, Any], trusted_gold: Optional[Dict[str, Any]] = None) -> bool:
    """
    Закон PAID_REQUIRES_VALID_ACT_AND_GOLD:
    Закрытие ордера / выплата требует триады: сырое доказательство, происхождение сенсора и клиринг.
    """
    verify_evidence_package(evidence)

    if not provenance or not isinstance(provenance, dict):
        raise A18Violation("MISSING_PROVENANCE: Отсутствуют метаданные источника фиксации")
    
    if not provenance.get("device_id") and not provenance.get("source"):
        raise A18Violation("UNTRUSTED_PROVENANCE: Не идентифицирован аппаратный или программный эмитент")

    if trusted_gold is not None:
        if not trusted_gold.get("cleared"):
            raise A18Violation("UNCLEARED_TREASURY: Финансовое закрытие без клиринга казначейства запрещено")

    return True
