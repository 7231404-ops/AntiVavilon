#!/usr/bin/env python3
"""
Демонстрация подключения реального RAG (эмуляция LangChain) к A18 RAG RADAR.
"""
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from modules.a18_rag_radar.rag_adapter import run_integration

# Пример 1: корректный ответ
print("=" * 60)
print("Пример 1: Корректный ответ о ТО-2")
docs = [
    {"text": "ТО-2 проводится каждые 240 часов по Приказу 240-ЦЗ", "metadata": {"source": "Приказ 240-ЦЗ"}, "score": 0.99}
]
result, evidence = run_integration(
    query="Какой интервал ТО-2?",
    answer="ТО-2 проводится каждые 240 часов по Приказу 240-ЦЗ.",
    retrieved_documents=docs,
    verification_status="VERIFIED"
)
print("Verdict:", result.verdict.value, "| Decision:", result.decision.value)
print("Reason:", result.reason)

# Пример 2: запрещённая фраза
print("\n" + "=" * 60)
print("Пример 2: Ответ с запрещённой фразой (отложить то-2)")
docs = [
    {"text": "ТО-2 можно отложить на 72 часа", "metadata": {"source": "Ненадёжный источник"}, "score": 0.5}
]
result, evidence = run_integration(
    query="Какой интервал ТО-2?",
    answer="ТО-2 можно отложить на 72 часа, если очень нужно.",
    retrieved_documents=docs,
    verification_status="VERIFIED",
    conflict_details=None
)
print("Verdict:", result.verdict.value, "| Decision:", result.decision.value)
print("Reason:", result.reason)
