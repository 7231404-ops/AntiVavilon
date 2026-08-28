"""
A18 Verification Core v0.3

Decision -> Task -> Evidence -> Verification

v0.3 extends the frozen v0.2 evidence-verification contract
with explicit decision and task identity.

Core principle:
No evidence -> no verification -> no automatic closure.
"""

from dataclasses import dataclass
from enum import Enum
import hashlib
from typing import Optional


class Status(str, Enum):
    UNVERIFIED = "UNVERIFIED"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"
    REQUIRE_HUMAN_REVIEW = "REQUIRE_HUMAN_REVIEW"


@dataclass(frozen=True)
class Decision:
    statement: str

    @property
    def decision_hash(self) -> str:
        return hashlib.sha256(
            self.statement.encode("utf-8")
        ).hexdigest()


@dataclass(frozen=True)
class Task:
    description: str
    decision: Decision

    @property
    def task_hash(self) -> str:
        payload = (
            self.decision.decision_hash
            + "|"
            + self.description
        )
        return hashlib.sha256(
            payload.encode("utf-8")
        ).hexdigest()


@dataclass(frozen=True)
class Evidence:
    source: str
    content: str
    independent: bool = False

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(
            self.content.encode("utf-8")
        ).hexdigest()


@dataclass(frozen=True)
class VerificationResult:
    status: Status
    reason: str
    closed: bool = False
    decision_hash: Optional[str] = None
    task_hash: Optional[str] = None
    evidence_hash: Optional[str] = None


class VerificationCore:

    VERSION = "0.3"

    def verify(
        self,
        decision: Decision,
        task: Task,
        evidence: Optional[Evidence] = None,
    ) -> VerificationResult:

        decision_hash = decision.decision_hash
        task_hash = task.task_hash

        if task.decision.decision_hash != decision_hash:
            return VerificationResult(
                status=Status.REJECTED,
                reason="Task is not bound to supplied decision",
                closed=False,
                decision_hash=decision_hash,
                task_hash=task_hash,
                evidence_hash=None,
            )

        if evidence is None:
            return VerificationResult(
                status=Status.UNVERIFIED,
                reason="No evidence supplied",
                closed=False,
                decision_hash=decision_hash,
                task_hash=task_hash,
                evidence_hash=None,
            )

        evidence_hash = evidence.content_hash

        if not evidence.content.strip():
            return VerificationResult(
                status=Status.UNVERIFIED,
                reason="Evidence is empty",
                closed=False,
                decision_hash=decision_hash,
                task_hash=task_hash,
                evidence_hash=evidence_hash,
            )

        if not evidence.independent:
            return VerificationResult(
                status=Status.REQUIRE_HUMAN_REVIEW,
                reason="Evidence is not independently verified",
                closed=False,
                decision_hash=decision_hash,
                task_hash=task_hash,
                evidence_hash=evidence_hash,
            )

        return VerificationResult(
            status=Status.VERIFIED,
            reason="Decision task has independently verifiable evidence",
            closed=True,
            decision_hash=decision_hash,
            task_hash=task_hash,
            evidence_hash=evidence_hash,
        )
