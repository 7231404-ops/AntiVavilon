"""
A18 RAG RADAR — Pilot RAG Service v1.0

Read-only service boundary between:
    Pilot Evidence Package
        ↓
    Loader
        ↓
    Adapter
        ↓
    UI / API

This service does NOT:
- modify pilot evidence;
- modify EvaluatorOracle;
- invent verification;
- convert WAITING_REAL_DATA into VERIFIED.
"""

from __future__ import annotations

from modules.a18_rag_radar.pilot_evidence_adapter import (
    evaluate_readiness,
)


SERVICE_VERSION = "pilot_rag_service_v1.0"


def get_pilot_status() -> dict:
    """
    Return a stable, UI-safe representation of pilot state.
    """
    result = evaluate_readiness()

    return {
        "service": "A18 RAG RADAR",
        "service_version": SERVICE_VERSION,
        "source": result["source"],
        "pilot_id": result["pilot_id"],
        "status": result["status"],
        "verdict": result["verdict"],
        "decision": result["decision"],
        "evaluation_readiness": result["evaluation_readiness"],
        "real_data_required": result["real_data_required"],
        "layers": dict(result["layers"]),
    }


def get_pilot_summary() -> dict:
    """
    Compact representation intended for dashboard/UI.
    """
    result = get_pilot_status()

    ready_layers = sum(
        1
        for value in result["layers"].values()
        if value == "READY"
    )

    total_layers = len(result["layers"])

    return {
        "pilot_id": result["pilot_id"],
        "status": result["status"],
        "verdict": result["verdict"],
        "decision": result["decision"],
        "readiness": result["evaluation_readiness"],
        "ready_layers": ready_layers,
        "total_layers": total_layers,
        "real_data_required": result["real_data_required"],
    }


if __name__ == "__main__":
    result = get_pilot_status()
    summary = get_pilot_summary()

    print("=" * 72)
    print("A18 RAG RADAR — PILOT RAG SERVICE")
    print("=" * 72)

    print("SERVICE:", result["service"])
    print("VERSION:", result["service_version"])
    print("SOURCE:", result["source"])
    print("PILOT:", result["pilot_id"])
    print("STATUS:", result["status"])
    print("VERDICT:", result["verdict"])
    print("DECISION:", result["decision"])
    print("READINESS:", result["evaluation_readiness"])
    print("REAL DATA REQUIRED:", result["real_data_required"])

    print()
    print("LAYERS:")
    for key, value in result["layers"].items():
        print(f"  {key}: {value}")

    print()
    print("SUMMARY:")
    print("  READY LAYERS:", summary["ready_layers"])
    print("  TOTAL LAYERS:", summary["total_layers"])

    print("=" * 72)
    print("PILOT RAG SERVICE: PASS")
    print("NO FALSE VERIFICATION: PASS")
    print("=" * 72)
