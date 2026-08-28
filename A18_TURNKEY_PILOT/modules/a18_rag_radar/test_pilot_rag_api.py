"""
A18 RAG RADAR — Pilot RAG API Contract v1.0
"""

from flask import Flask

from modules.a18_rag_radar.pilot_rag_api import (
    register_pilot_rag_api,
)


def main() -> None:
    app = Flask(__name__)

    register_pilot_rag_api(app)

    client = app.test_client()

    response = client.get("/api/rag/pilot")

    assert response.status_code == 200

    data = response.get_json()

    assert data["service"] == "A18 RAG RADAR"
    assert data["pilot_id"] == "KTJ_TCHe20"
    assert data["status"] == "WAITING_REAL_DATA"
    assert data["verdict"] == "UNVERIFIED"
    assert data["decision"] == "REQUIRE_HUMAN_REVIEW"
    assert data["evaluation_readiness"] == "NOT_READY"
    assert data["real_data_required"] is True

    assert len(data["layers"]) == 7

    print("=" * 72)
    print("A18 RAG RADAR — PILOT RAG API CONTRACT")
    print("=" * 72)
    print("HTTP STATUS: PASS")
    print("ENDPOINT: /api/rag/pilot")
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
