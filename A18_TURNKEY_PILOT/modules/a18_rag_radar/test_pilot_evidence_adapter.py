"""
A18 RAG RADAR — Pilot Evidence Adapter Contract Test v1.0
"""

from modules.a18_rag_radar.pilot_evidence_adapter import (
    build_oracle_input,
    evaluate_readiness,
)
from modules.a18_adapters.evaluator_v0_8 import EvaluatorOracle


EXPECTED_RULESET = (
    "7f3c7c7565af1c2a3ada1dc7d3f8bf081631319454435608defc84c87624af5f"
)


def main() -> None:
    data = build_oracle_input()

    assert data["pilot_id"] == "KTJ_TCHe20"
    assert data["status"] == "WAITING_REAL_DATA"

    # Evidence state must remain unverified.
    assert data["verdict"] == "UNVERIFIED"
    assert data["decision"] == "REQUIRE_HUMAN_REVIEW"

    # Adapter must not claim evaluation readiness.
    readiness = evaluate_readiness()
    assert readiness["evaluation_readiness"] == "NOT_READY"

    # Frozen Oracle boundary.
    oracle = EvaluatorOracle()

    assert len(oracle.rules) == 4
    assert oracle.ruleset_hash == EXPECTED_RULESET

    print("=" * 72)
    print("A18 RAG RADAR — PILOT ADAPTER CONTRACT")
    print("=" * 72)
    print("PILOT:", data["pilot_id"])
    print("STATUS:", data["status"])
    print("VERDICT:", data["verdict"])
    print("DECISION:", data["decision"])
    print("READINESS:", readiness["evaluation_readiness"])
    print("ORACLE RULES:", len(oracle.rules))
    print("ORACLE SHA256:", oracle.ruleset_hash)
    print("=" * 72)
    print("ADAPTER CONTRACT: PASS")
    print("ORACLE BOUNDARY: PASS")
    print("NO FALSE VERIFICATION: PASS")
    print("=" * 72)


if __name__ == "__main__":
    main()
