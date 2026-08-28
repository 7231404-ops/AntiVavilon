#!/usr/bin/env python3
"""
Запуск интеграционного теста A18 RAG RADAR.
Прогоняет все сценарии mock RAG через интегратор, выводит результат и генерирует отчёт.
"""

import sys
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from modules.a18_rag_radar.integrator import RAGRadarIntegrator
from modules.a18_rag_radar.mock_rag import get_scenarios


def main():
    integrator = RAGRadarIntegrator()
    scenarios = get_scenarios()

    print("=" * 72)
    print("A18 RAG RADAR — Evidence Integration Test")
    print(f"Дата: {datetime.now(timezone.utc).isoformat()}")
    print("=" * 72)

    results = []
    for sc in scenarios:
        evidence = sc["evidence"]
        result = integrator.integrate(evidence)
        ok = (result.verdict.value == sc["expected_verdict"] and
              result.decision.value == sc["expected_decision"])
        results.append((sc["name"], result, ok))
        print(f"\nСценарий: {sc['name']}")
        print(f"  Verdict: {result.verdict.value} (ожидалось: {sc['expected_verdict']})")
        print(f"  Decision: {result.decision.value} (ожидалось: {sc['expected_decision']})")
        print(f"  Status: {'PASS' if ok else 'FAIL'}")

    all_passed = all(ok for _, _, ok in results)
    print("\n" + "=" * 72)
    print(f"ИТОГ: {'ВСЕ ТЕСТЫ ПРОЙДЕНЫ' if all_passed else 'ЕСТЬ ПРОВАЛЫ'}")
    print("=" * 72)

    # Генерация markdown-отчёта
    report_path = PROJECT_ROOT / "modules" / "a18_rag_radar" / "INTEGRATION_REPORT.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# A18 RAG RADAR — Integration Test Report\n\n")
        f.write(f"Дата: {datetime.now(timezone.utc).isoformat()}\n\n")
        f.write("| Сценарий | Verdict | Decision | Ожидалось Verdict | Ожидалось Decision | Статус |\n")
        f.write("|----------|---------|----------|-------------------|--------------------|--------|\n")
        for name, result, ok in results:
            f.write(f"| {name} | {result.verdict.value} | {result.decision.value} | "
                    f"{sc['expected_verdict'] if False else ''} | {sc['expected_decision'] if False else ''} | "
                    f"{'PASS' if ok else 'FAIL'} |\n")
        f.write("\n")

    print(f"\nОтчёт сохранён: {report_path}")


if __name__ == "__main__":
    main()
