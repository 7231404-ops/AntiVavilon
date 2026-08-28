"""
A18 RAG RADAR -> A18 CORE v1.0 adapter.

IMPORTANT:
This module does not modify A18 CORE.
It only translates RAG evidence into the canonical
Decision/Evidence protocol.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json

from core.decision_evidence import Decision, Evidence


CORE_RELEASE = "a18-core-v1.0"


@dataclass(frozen=True)
class RAGEvidence:
    query: str
    answer: str
    source: str
    rule_id: str
    confidence: float


def evidence_hash(evidence: RAGEvidence) -> str:
    payload = {
        "query": evidence.query,
        "answer": evidence.answer,
        "source": evidence.source,
        "rule_id": evidence.rule_id,
        "confidence": evidence.confidence,
    }

    canonical = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    return sha256(canonical.encode("utf-8")).hexdigest()


def build_core_evidence(evidence: RAGEvidence) -> Evidence:
    return Evidence(
        source="A18_RAG_RADAR",
        data={
            "core_release": CORE_RELEASE,
            "query": evidence.query,
            "answer": evidence.answer,
            "source": evidence.source,
            "rule_id": evidence.rule_id,
            "confidence": evidence.confidence,
            "evidence_hash": evidence_hash(evidence),
        },
    )


def create_decision(
    evidence: RAGEvidence,
) -> Decision:
    core_evidence = build_core_evidence(evidence)

    decision = Decision(
        decision_id="A18_RAG_RADAR_DECISION",
        owner="A18_RAG_RADAR",
    )

    decision.attach_evidence(core_evidence)

    return decision
