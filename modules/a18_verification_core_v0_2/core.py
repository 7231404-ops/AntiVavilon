"""
A18 Verification Core v0.2

Independent Reproducibility Gate.

Principle:
The same evidence must produce the same identity
and the same verification result across independent runs.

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
class Evidence:
    source: str
    content: str
    independent: bool = False

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(
            self.content.encode("utf-8")
        ).hexdigest()


@dataclass
class Claim:
    statement: str
    evidence: Optional[Evidence] = None
    status: Status = Status.UNVERIFIED


@dataclass(frozen=True)
class VerificationResult:
    status: Status
    reason: str
    closed: bool = False
    evidence_hash: Optional[str] = None


class VerificationCore:

    VERSION = "0.2"

    def verify(self, claim: Claim) -> VerificationResult:

        if claim.evidence is None:
            claim.status = Status.UNVERIFIED
            return VerificationResult(
                status=Status.UNVERIFIED,
                reason="No evidence supplied",
                closed=False,
                evidence_hash=None,
            )

        evidence_hash = claim.evidence.content_hash

        if not claim.evidence.content.strip():
            claim.status = Status.UNVERIFIED
            return VerificationResult(
                status=Status.UNVERIFIED,
                reason="Evidence is empty",
                closed=False,
                evidence_hash=evidence_hash,
            )

        if not claim.evidence.independent:
            claim.status = Status.REQUIRE_HUMAN_REVIEW
            return VerificationResult(
                status=Status.REQUIRE_HUMAN_REVIEW,
                reason="Evidence is not independently verified",
                closed=False,
                evidence_hash=evidence_hash,
            )

        claim.status = Status.VERIFIED

        return VerificationResult(
            status=Status.VERIFIED,
            reason="Claim has independently verifiable evidence",
            closed=True,
            evidence_hash=evidence_hash,
        )


def reproducibility_check(
    result1: VerificationResult,
    result2: VerificationResult,
) -> bool:
    """
    Independent Reproducibility Gate.

    PASS only when verification identity and outcome
    are identical across two independent runs.
    """
    return (
        result1.status == result2.status
        and result1.closed == result2.closed
        and result1.evidence_hash == result2.evidence_hash
    )
