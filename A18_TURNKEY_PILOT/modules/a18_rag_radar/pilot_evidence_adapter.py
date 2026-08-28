"""
A18 RAG RADAR — Pilot Evidence Adapter v1.0

Purpose:
    Bridge normalized pilot evidence to EvaluatorOracle v0.8.

Rules:
    - read-only access to pilot evidence
    - does not modify EvaluatorOracle
    - does not make independent audit decisions
    - WAITING_REAL_DATA remains UNVERIFIED
"""

from __future__ import annotations

from modules.a18_rag_radar.pilot_evidence_loader import (
    load_and_normalize,
)


ORACLE_VERSION = "EvaluatorOracle v0.8"


def build_oracle_input() -> dict:
    """
    Convert normalized pilot evidence into a stable Oracle input envelope.
    """
    pilot = load_and_normalize()

    return {
        "source": "A18_KTJ_TCHe20_EVIDENCE_PACKAGE_v1.0",
        "oracle": ORACLE_VERSION,
        "pilot_id": pilot["pilot_id"],
        "status": pilot["status"],
        "verdict": pilot["verdict"],
        "decision": pilot["decision"],
        "layers": dict(pilot["layers"]),
        "real_data_required": pilot["real_data_required"],
    }


def evaluate_readiness() -> dict:
    """
    Determine whether the pilot package is ready to enter
    evidence evaluation.

    This is NOT an audit verdict.
    """
    data = build_oracle_input()

    if data["status"] == "WAITING_REAL_DATA":
        readiness = "NOT_READY"
    elif data["status"] == "READY":
        readiness = "READY"
    else:
        readiness = "NOT_READY"

    return {
        **data,
        "evaluation_readiness": readiness,
    }


if __name__ == "__main__":
    result = evaluate_readiness()

    print("=" * 72)
    print("A18 RAG RADAR — PILOT EVIDENCE ADAPTER")
    print("=" * 72)
    print("SOURCE:", result["source"])
    print("ORACLE:", result["oracle"])
    print("PILOT:", result["pilot_id"])
    print("STATUS:", result["status"])
    print("VERDICT:", result["verdict"])
    print("DECISION:", result["decision"])
    print("READINESS:", result["evaluation_readiness"])
    print("REAL DATA REQUIRED:", result["real_data_required"])
    print("=" * 72)
    print("PILOT ADAPTER: PASS")
    print("=" * 72)
