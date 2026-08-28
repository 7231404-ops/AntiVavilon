"""
A18 RAG RADAR — Pilot RAG Service Contract v1.0
"""

from modules.a18_rag_radar.pilot_rag_service import (
    get_pilot_status,
    get_pilot_summary,
)


def main() -> None:
    result = get_pilot_status()
    summary = get_pilot_summary()

    assert result["service"] == "A18 RAG RADAR"
    assert result["pilot_id"] == "KTJ_TCHe20"

    # Critical invariant:
    # package is not backed by real operational data yet.
    assert result["status"] == "WAITING_REAL_DATA"
    assert result["verdict"] == "UNVERIFIED"
    assert result["decision"] == "REQUIRE_HUMAN_REVIEW"
    assert result["evaluation_readiness"] == "NOT_READY"
    assert result["real_data_required"] is True

    # All seven structural layers are currently READY,
    # but this does NOT mean the pilot is verified.
    assert len(result["layers"]) == 7
    assert summary["ready_layers"] == 7
    assert summary["total_layers"] == 7

    print("=" * 72)
    print("A18 RAG RADAR — PILOT RAG SERVICE CONTRACT")
    print("=" * 72)
    print("SERVICE: PASS")
    print("PILOT: PASS")
    print("STATUS: PASS")
    print("VERDICT: PASS")
    print("DECISION: PASS")
    print("READINESS: PASS")
    print("REAL DATA FLAG: PASS")
    print("LAYERS: PASS")
    print("NO FALSE VERIFICATION: PASS")
    print("=" * 72)


if __name__ == "__main__":
    main()
