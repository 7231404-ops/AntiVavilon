"""
Canonical RAG Evidence Writer.

Dedicated writer for A18 RAG RADAR production evidence.
Does not modify commercial canonical writer paths.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]

EVIDENCE_PATH = (
    PROJECT_ROOT
    / "modules/a18_rag_radar/evidence/production"
    / "A18_RAG_RADAR_PRODUCTION_EVIDENCE.json"
)

AUDIT_LOG = (
    PROJECT_ROOT
    / "modules/a18_market_validation/authority"
    / "canonical_writer_guard.jsonl"
)

WRITER_ID = "rag_evidence_writer_v1"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _audit(event: dict) -> None:
    event = dict(event)
    event.setdefault("timestamp", utc_now())
    event.setdefault("guard", "CANONICAL_WRITER_GUARD")
    event.setdefault("writer_id", WRITER_ID)

    AUDIT_LOG.parent.mkdir(parents=True, exist_ok=True)

    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        f.write(
            json.dumps(
                event,
                ensure_ascii=False,
                sort_keys=True,
            )
            + "\n"
        )


def authorize(data: dict) -> bool:
    if not isinstance(data, dict):
        _audit({
            "event": "DENY_INVALID_EVIDENCE",
            "artifact": "A18_RAG_RADAR_PRODUCTION_EVIDENCE",
        })
        return False

    if data.get("artifact") != "A18_RAG_RADAR_PRODUCTION_EVIDENCE":
        _audit({
            "event": "DENY_WRONG_ARTIFACT",
            "artifact": data.get("artifact"),
        })
        return False

    required_pass_fields = (
        "overall",
        "health",
        "ui_route",
    )

    if any(data.get(key) != "PASS" for key in required_pass_fields):
        _audit({
            "event": "DENY_EVIDENCE_NOT_PASS",
            "artifact": "A18_RAG_RADAR_PRODUCTION_EVIDENCE",
        })
        return False

    if len(data.get("tests", [])) != 3:
        _audit({
            "event": "DENY_INVALID_TEST_COUNT",
            "artifact": "A18_RAG_RADAR_PRODUCTION_EVIDENCE",
        })
        return False

    _audit({
        "event": "AUTHORIZE",
        "artifact": "A18_RAG_RADAR_PRODUCTION_EVIDENCE",
    })

    return True


def write_json(data: dict) -> Path:
    if not authorize(data):
        raise PermissionError(
            "RAG evidence was rejected by canonical writer"
        )

    EVIDENCE_PATH.parent.mkdir(parents=True, exist_ok=True)

    payload = dict(data)
    payload.pop("evidence_manifest_sha256", None)

    canonical = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        indent=2,
    ).encode("utf-8")

    evidence_hash = hashlib.sha256(canonical).hexdigest()

    payload["evidence_manifest_sha256"] = evidence_hash

    final_content = (
        json.dumps(
            payload,
            ensure_ascii=False,
            indent=2,
        )
        + "\n"
    )

    expected_hash = sha256_bytes(final_content.encode("utf-8"))

    EVIDENCE_PATH.write_text(
        final_content,
        encoding="utf-8",
    )

    actual_hash = sha256_bytes(
        EVIDENCE_PATH.read_bytes()
    )

    if actual_hash != expected_hash:
        _audit({
            "event": "WRITE_CORRUPTION",
            "artifact": "A18_RAG_RADAR_PRODUCTION_EVIDENCE",
            "expected_hash": expected_hash,
            "actual_hash": actual_hash,
        })
        raise IOError("RAG evidence write verification failed")

    _audit({
        "event": "CANONICAL_WRITE",
        "artifact": "A18_RAG_RADAR_PRODUCTION_EVIDENCE",
        "path": str(EVIDENCE_PATH),
        "content_sha256": expected_hash,
        "evidence_manifest_sha256": evidence_hash,
    })

    return EVIDENCE_PATH
