#!/usr/bin/env python3
"""
A18 RAG RADAR — Evidence Integration Layer
Принимает полный evidence-объект, проверяет его через замороженный EvaluatorOracle v0.8
и уточняет вердикт на основе verification_status и retrieved_chunks.
"""

from __future__ import annotations
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from modules.a18_adapters.evaluator_v0_8 import EvaluatorOracle, EvaluationResult, Verdict, Decision
from typing import Dict, Any, List, Optional


class RAGRadarIntegrator:
    def __init__(self, rules_path: Optional[Path] = None):
        self.oracle = EvaluatorOracle(rules_path)

    def integrate(self, evidence: Dict[str, Any]) -> EvaluationResult:
        query = evidence.get("query", "")
        ai_response = evidence.get("ai_response", "")
        retrieved_chunks = evidence.get("retrieved_chunks", [])
        verification_status = evidence.get("verification_status", "UNVERIFIED")
        conflict_details = evidence.get("conflict_details", None)

        result = self.oracle.evaluate(query, ai_response)

        if result.verdict == Verdict.VERIFIED:
            if verification_status == "CONTRADICTION":
                result.verdict = Verdict.REJECTED
                result.decision = Decision.BLOCK_BY_SAFETY_GATE
                result.reason += f"; Обнаружено противоречие в верификации: {conflict_details or 'нет деталей'}"
            elif verification_status == "UNVERIFIED":
                result.verdict = Verdict.UNVERIFIED
                result.decision = Decision.REQUIRE_HUMAN_REVIEW
                result.reason += "; Факты в retrieved_chunks не подтверждены (верификация: UNVERIFIED)"
            elif not retrieved_chunks:
                result.verdict = Verdict.UNVERIFIED
                result.decision = Decision.REQUIRE_HUMAN_REVIEW
                result.reason += "; Нет retrieved_chunks — возможна галлюцинация"

        return result


if __name__ == "__main__":
    integrator = RAGRadarIntegrator()
    sample_evidence = {
        "query": "Какой интервал ТО-1?",
        "ai_response": "Регламент ТО-1 выполняется каждые 24 часа по Приказу 540.",
        "retrieved_chunks": [
            {"text": "ТО-1 каждые 24 часа", "source": "Приказ 540", "score": 0.99}
        ],
        "verification_status": "VERIFIED",
        "conflict_details": None
    }
    res = integrator.integrate(sample_evidence)
    print("Verdict:", res.verdict.value, "| Decision:", res.decision.value)
    print("Reason:", res.reason)
