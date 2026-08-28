#!/usr/bin/env python3
"""
Адаптер для подключения реального RAG-пайплайна к A18 RAG RADAR.

Ожидается, что внешний RAG предоставляет:
  - query: исходный запрос
  - answer: сгенерированный ответ
  - retrieved_documents: список документов, каждый с полями text, metadata (источник) и score (опционально)
  - verification: результат фактической проверки (можно передать вручную или получить от внешнего сервиса)

Функция build_evidence() преобразует это в формат, который понимает RAGRadarIntegrator.
"""

from typing import List, Dict, Any, Optional


def build_evidence(
    query: str,
    answer: str,
    retrieved_documents: List[Dict[str, Any]],
    verification_status: str = "UNVERIFIED",
    conflict_details: Optional[str] = None
) -> Dict[str, Any]:
    """
    Преобразует выход реального RAG в evidence-объект.
    """
    retrieved_chunks = []
    for doc in retrieved_documents:
        chunk = {
            "text": doc.get("text", doc.get("page_content", "")),
            "source": doc.get("metadata", {}).get("source", "unknown") if isinstance(doc.get("metadata"), dict) else str(doc.get("source", "unknown")),
            "score": float(doc.get("score", 0.0))
        }
        retrieved_chunks.append(chunk)

    return {
        "query": query,
        "ai_response": answer,
        "retrieved_chunks": retrieved_chunks,
        "verification_status": verification_status,
        "conflict_details": conflict_details
    }


def run_integration(
    query: str,
    answer: str,
    retrieved_documents: List[Dict[str, Any]],
    verification_status: str = "UNVERIFIED",
    conflict_details: Optional[str] = None
):
    """
    Полный цикл: принимаем сырые данные от RAG, прогоняем через интегратор, возвращаем результат.
    """
    import sys
    from pathlib import Path
    PROJECT_ROOT = Path(__file__).parent.parent.parent
    sys.path.insert(0, str(PROJECT_ROOT))

    from modules.a18_rag_radar.integrator import RAGRadarIntegrator

    integrator = RAGRadarIntegrator()
    evidence = build_evidence(query, answer, retrieved_documents, verification_status, conflict_details)
    result = integrator.integrate(evidence)
    return result, evidence
