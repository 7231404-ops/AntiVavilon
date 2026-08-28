"""
A18 RAG RADAR -> A18 Verification Core v0.5.1 Adapter.

IMPORTANT:
- Verification Core v0.5.1 is FROZEN.
- EvaluatorOracle v0.8 is FROZEN.
- This adapter does not modify either core.
- RAG RADAR supplies evidence; Verification Core owns verification.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from modules.a18_verification_core_v0_5_1.core import (
    AuditTrail,
    Decision,
    Evidence,
    Task,
    VerificationCore,
    VerificationResult,
)


CORE_VERSION = "a18-verification-core-v0.5.1"
ADAPTER_VERSION = "a18-rag-radar-verification-adapter-v0.1"


@dataclass(frozen=True)
class RAGVerificationInput:
    query: str
    answer: str
    source: str
    evidence_content: str = ""
    independent: bool = False
    verification_status: str = "UNVERIFIED"
    conflict_details: Optional[str] = None


@dataclass(frozen=True)
class RAGVerificationOutput:
    result: VerificationResult
    audit_id: int


def build_decision(data: RAGVerificationInput) -> Decision:
    return Decision(
        statement=data.query,
    )


def build_task(
    decision: Decision,
    data: RAGVerificationInput,
) -> Task:
    return Task(
        description=data.answer,
        decision=decision,
    )


def build_evidence(data: RAGVerificationInput) -> Evidence:
    return Evidence(
        source=data.source,
        content=data.evidence_content,
        independent=data.independent,
    )


def verify(
    data: RAGVerificationInput,
    audit_path: str | Path,
) -> RAGVerificationOutput:
    """
    Canonical RAG -> Verification Core path.

    The adapter does not create a VERIFIED verdict itself.
    VerificationCore is authoritative.
    """

    decision = build_decision(data)
    task = build_task(decision, data)

    # Empty evidence means "no evidence" and must reach
    # the frozen core as None, not as fabricated evidence.
    if data.evidence_content:
        evidence = build_evidence(data)
    else:
        evidence = None

    core = VerificationCore()

    result = core.verify(
        decision,
        task,
        evidence,
    )

    audit = AuditTrail(audit_path)
    audit_id = audit.record(result)

    return RAGVerificationOutput(
        result=result,
        audit_id=audit_id,
    )


def verify_rag_result(
    *,
    query: str,
    answer: str,
    source: str,
    evidence_content: str = "",
    independent: bool = False,
    verification_status: str = "UNVERIFIED",
    conflict_details: Optional[str] = None,
    audit_path: str | Path = "data/a18_rag_verification_audit.db",
) -> RAGVerificationOutput:
    data = RAGVerificationInput(
        query=query,
        answer=answer,
        source=source,
        evidence_content=evidence_content,
        independent=independent,
        verification_status=verification_status,
        conflict_details=conflict_details,
    )

    return verify(data, audit_path)
