"""
A18 RAG RADAR — Pilot Evidence Loader v1.0

Read-only adapter for:
A18_KTJ_TCHe20_EVIDENCE_PACKAGE_v1.0

IMPORTANT:
- does not modify pilot evidence
- does not make audit decisions
- does not replace EvaluatorOracle
"""

from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

PILOT_DIR = (
    PROJECT_ROOT
    / "reports"
    / "pilot_evidence"
    / "A18_KTJ_TCHe20_EVIDENCE_PACKAGE_v1.0"
)


def _load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_pilot_package() -> dict:
    if not PILOT_DIR.exists():
        raise FileNotFoundError(
            f"Pilot evidence package not found: {PILOT_DIR}"
        )

    registry = _load_json(
        PILOT_DIR / "evidence_registry.json"
    )

    decision_log = _load_json(
        PILOT_DIR / "decision_log.json"
    )

    measurement_state = _load_json(
        PILOT_DIR / "measurement_state.json"
    )

    roi_model = _load_json(
        PILOT_DIR / "roi_model.json"
    )

    return {
        "pilot_id": registry.get("pilot_id"),
        "timestamp": registry.get("timestamp"),
        "status": registry.get("status"),
        "layers": registry.get("layers", {}),
        "decision_log": decision_log,
        "measurement_state": measurement_state,
        "roi_model": roi_model,
    }


def normalize_pilot_state(package: dict) -> dict:
    status = package.get("status")

    if status == "WAITING_REAL_DATA":
        verdict = "UNVERIFIED"
        decision = "REQUIRE_HUMAN_REVIEW"
    elif status == "READY":
        verdict = "UNVERIFIED"
        decision = "REQUIRE_HUMAN_REVIEW"
    else:
        verdict = "UNVERIFIED"
        decision = "REQUIRE_HUMAN_REVIEW"

    return {
        "pilot_id": package.get("pilot_id"),
        "status": status,
        "verdict": verdict,
        "decision": decision,
        "layers": package.get("layers", {}),
        "real_data_required": package.get(
            "roi_model", {}
        ).get("real_values_required"),
    }


def load_and_normalize() -> dict:
    package = load_pilot_package()
    return normalize_pilot_state(package)


if __name__ == "__main__":
    result = load_and_normalize()

    print("=" * 72)
    print("A18 RAG RADAR — PILOT EVIDENCE LOADER")
    print("=" * 72)
    print("PILOT:", result["pilot_id"])
    print("STATUS:", result["status"])
    print("VERDICT:", result["verdict"])
    print("DECISION:", result["decision"])
    print("REAL DATA REQUIRED:", result["real_data_required"])
    print("LAYERS:")

    for key, value in result["layers"].items():
        print(f"  {key}: {value}")

    print("=" * 72)
    print("PILOT LOADER: PASS")
    print("=" * 72)
