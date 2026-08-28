"""
A18 Verification Core v0.1

Universal verification loop:

CLAIM
  -> EVIDENCE
  -> GAP
  -> DECISION
  -> ACTION
  -> VERIFICATION

Core principle:
No evidence -> no verification -> no automatic closure.
"""

from dataclasses import dataclass
import hashlib
from enum import Enum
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


@dataclass
class VerificationResult:
    status: Status
    reason: str
    closed: bool = False
    evidence_hash: Optional[str] = None


class VerificationCore:

    VERSION = "0.1"

    def verify(self, claim: Claim) -> VerificationResult:

        if claim.evidence is None:
            claim.status = Status.UNVERIFIED

            return VerificationResult(
                status=Status.UNVERIFIED,
                reason="No evidence supplied",
                closed=False,
            )

        if not claim.evidence.content.strip():
            claim.status = Status.UNVERIFIED

            return VerificationResult(
                status=Status.UNVERIFIED,
                reason="Evidence is empty",
                closed=False,
                evidence_hash=claim.evidence.content_hash,
            )

        if not claim.evidence.independent:
            claim.status = Status.REQUIRE_HUMAN_REVIEW

            return VerificationResult(
                status=Status.REQUIRE_HUMAN_REVIEW,
                reason="Evidence is not independently verified",
                closed=False,
                evidence_hash=claim.evidence.content_hash,
            )

        claim.status = Status.VERIFIED

        return VerificationResult(
            status=Status.VERIFIED,
            reason="Claim has independently verifiable evidence",
            closed=True,
            evidence_hash=claim.evidence.content_hash,
        )
