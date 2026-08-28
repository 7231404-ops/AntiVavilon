"""
Canonical Writer Guard – v1.3.1 (hash fix)
"""
from __future__ import annotations

import hashlib, json, shutil
from datetime import datetime, timezone
from pathlib import Path
from .release_paths import PATHS as CANONICAL_PATHS
from .canonical_signer import sign_and_save

CANONICAL_WRITERS = {
    "release": {"release_writer"},
    "deal": {"deal_writer"},
    "contract": {"contract_writer"},
    "invoice": {"invoice_writer"},
    "payment": {"payment_writer"},
}

AUDIT_LOG = Path(__file__).resolve().parent / "canonical_writer_guard.jsonl"

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def audit(event: dict) -> None:
    event.setdefault("timestamp", utc_now())
    event.setdefault("guard", "CANONICAL_WRITER_GUARD")
    with open(AUDIT_LOG, "a") as f:
        f.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")

def _self_check():
    try:
        check_file = Path(__file__).resolve().parent / "guard_self_check.json"
        if not check_file.exists():
            return False
        expected = json.loads(check_file.read_text())
        base = Path(__file__).resolve().parent
        for fname, expected_hash in expected.items():
            fpath = base / fname
            if not fpath.exists():
                return False
            if hashlib.sha256(fpath.read_bytes()).hexdigest() != expected_hash:
                return False
        return True
    except Exception:
        return False

def authorize(artifact: str, writer_id: str, data: dict | None = None) -> bool:
    if not _self_check():
        audit({"event": "DENY_GUARD_TAMPERED", "artifact": artifact, "writer_id": writer_id})
        return False
    expected = CANONICAL_WRITERS.get(artifact)
    if expected is None:
        audit({"event": "DENY_UNKNOWN_ARTIFACT", "artifact": artifact, "writer_id": writer_id})
        return False
    if writer_id not in expected:
        audit({"event": "DENY_UNAUTHORIZED_WRITER", "artifact": artifact, "writer_id": writer_id, "allowed": sorted(expected)})
        return False
    if data and artifact == "payment":
        if data.get("commercial_state", {}).get("revenue_realized") is True:
            audit({"event": "DENY_REVENUE_REALIZED", "artifact": artifact, "writer_id": writer_id})
            return False
    audit({"event": "AUTHORIZE", "artifact": artifact, "writer_id": writer_id})
    return True

def write_json(artifact: str, data: dict, writer_id: str, backup_previous: bool = True) -> Path:
    if not authorize(artifact, writer_id, data=data):
        raise PermissionError(f"Writer '{writer_id}' is not authorized for artifact '{artifact}'")
    expected_path = CANONICAL_PATHS.get(artifact)
    if expected_path is None:
        raise ValueError(f"Unknown artifact '{artifact}'")
    expected_path.parent.mkdir(parents=True, exist_ok=True)

    canonical_json = json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2)
    file_content = canonical_json + "\n"
    expected_hash = sha256_bytes(file_content.encode())

    backup_path = None
    if backup_previous and expected_path.exists():
        backup_path = expected_path.with_suffix(".backup")
        shutil.copy2(expected_path, backup_path)

    expected_path.write_text(file_content, encoding="utf-8")
    actual_hash = sha256_bytes(expected_path.read_bytes())

    if actual_hash != expected_hash:
        if backup_path and backup_path.exists():
            shutil.copy2(backup_path, expected_path)
            audit({"event": "ROLLBACK", "artifact": artifact, "writer_id": writer_id, "expected_hash": expected_hash, "actual_hash": actual_hash})
        else:
            audit({"event": "WRITE_CORRUPTION", "artifact": artifact, "writer_id": writer_id, "expected_hash": expected_hash, "actual_hash": actual_hash})
        raise IOError(f"Write verification failed for {artifact}: hash mismatch")
    else:
        if backup_path:
            backup_path.unlink(missing_ok=True)
        audit({"event": "CANONICAL_WRITE", "artifact": artifact, "writer_id": writer_id, "path": str(expected_path), "content_sha256": expected_hash})

        sign_and_save(expected_path)
    return expected_path
