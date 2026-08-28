"""
A18 RAG RADAR — Pilot Integration Contract v1.0

Checks:
- pilot evidence is readable;
- adapter preserves UNVERIFIED state;
- EvaluatorOracle remains frozen;
- no pilot data can silently become VERIFIED.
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
    pilot = build_oracle_input()

    assert pilot["source"] == (
        "A18_KTJ_TCHe20_EVIDENCE_PACKAGE_v1.0"
    )

    assert pilot["pilot_id"] == "KTJ_TCHe20"
    assert pilot["status"] == "WAITING_REAL_DATA"

    # Critical safety invariant:
    # pilot package without real data cannot become verified.
    assert pilot["verdict"] == "UNVERIFIED"
    assert pilot["decision"] == "REQUIRE_HUMAN_REVIEW"

    readiness = evaluate_readiness()

    assert readiness["evaluation_readiness"] == "NOT_READY"
    assert readiness["real_data_required"] is True

    # Frozen Oracle boundary.
    oracle = EvaluatorOracle()

    assert len(oracle.rules) == 4
    assert oracle.ruleset_hash == EXPECTED_RULESET

    print("=" * 72)
    print("A18 RAG RADAR — PILOT INTEGRATION CONTRACT")
    print("=" * 72)
    print("SOURCE:", pilot["source"])
    print("PILOT:", pilot["pilot_id"])
    print("STATUS:", pilot["status"])
    print("VERDICT:", pilot["verdict"])
    print("DECISION:", pilot["decision"])
    print("READINESS:", readiness["evaluation_readiness"])
    print("REAL DATA REQUIRED:", readiness["real_data_required"])
    print("ORACLE RULES:", len(oracle.rules))
    print("ORACLE SHA256:", oracle.ruleset_hash)
    print("=" * 72)
    print("PILOT LOADER: PASS")
    print("PILOT ADAPTER: PASS")
    print("NO FALSE VERIFICATION: PASS")
    print("FROZEN ORACLE: PASS")
    print("PILOT INTEGRATION: PASS")
    print("=" * 72)


if __name__ == "__main__":
    main()
