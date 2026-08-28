"""A18 Contracts: базовые модели Evidence и Verification."""

from dataclasses import dataclass, asdict
from typing import Optional
import uuid
from datetime import datetime, timezone


@dataclass
class Evidence:
    """Артефакт, полученный в результате выполнения задачи."""
    evidence_id: str
    source: str
    type: str
    created_at: str
    sha256: str
    object_uri: str
    workflow_id: str
    decision_id: str
    task_id: str
    agent_id: str
    status: str = "CREATED"   # CREATED | REJECTED

    @staticmethod
    def new(source: str, type_: str, sha256: str, object_uri: str,
            workflow_id: str, decision_id: str, task_id: str,
            agent_id: str, created_at: Optional[str] = None) -> "Evidence":
        return Evidence(
            evidence_id=str(uuid.uuid4()),
            source=source,
            type=type_,
            created_at=created_at or datetime.now(timezone.utc).isoformat(),
            sha256=sha256,
            object_uri=object_uri,
            workflow_id=workflow_id,
            decision_id=decision_id,
            task_id=task_id,
            agent_id=agent_id,
            status="CREATED"
        )

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Verification:
    """Результат проверки Evidence по определённому правилу."""
    verification_id: str
    evidence_id: str
    policy: str
    checked_at: str
    verifier: str
    result: str          # PASS | FAIL
    reason: str

    @staticmethod
    def new(evidence_id: str, policy: str, result: str, reason: str,
            verifier: str = "A18_VERIFICATION_ENGINE") -> "Verification":
        return Verification(
            verification_id=str(uuid.uuid4()),
            evidence_id=evidence_id,
            policy=policy,
            checked_at=datetime.now(timezone.utc).isoformat(),
            verifier=verifier,
            result=result,
            reason=reason
        )

    def to_dict(self) -> dict:
        return asdict(self)
