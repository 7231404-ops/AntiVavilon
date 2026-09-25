#!/usr/bin/env python3

import hashlib
import hmac
import json
from pathlib import Path
from typing import Any

from .db import get_conn


BASE_DIR = Path(__file__).resolve().parent.parent
EVIDENCE_DIR = BASE_DIR / "evidence"


class TrustedGoldGateViolation(Exception):
    pass


def _canonical_payload_bytes(payload: dict[str, Any]) -> bytes:
    canonical = {
        k: payload[k]
        for k in sorted(payload)
    }
    return json.dumps(
        canonical,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def _payload_hash(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        _canonical_payload_bytes(payload)
    ).hexdigest().upper()


def _verify_signature(
    payload: dict[str, Any],
    signature: str,
    algorithm: str,
    verification_key: str,
) -> None:
    if not verification_key:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: verification key is empty."
        )

    if algorithm != "hmac-sha256":
        raise TrustedGoldGateViolation(
            f"TRUSTED GOLD BLOCKED: unsupported signature algorithm: {algorithm}"
        )

    expected = hmac.new(
        verification_key.encode("utf-8"),
        _canonical_payload_bytes(payload),
        hashlib.sha256,
    ).hexdigest().upper()

    if not signature:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: source signature is empty."
        )

    if not hmac.compare_digest(expected, signature.upper()):
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: signature verification failed."
        )


def establish_trusted_gold(
    order_id: str,
    verification_key: str,
    verifier: str,
    *,
    allow_test_key: bool = False,
) -> dict[str, Any]:

    if not order_id:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: order_id is empty."
        )

    if not verifier:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: verifier is empty."
        )

    if verification_key == "TEST_ONLY_TCH20_KEY" and not allow_test_key:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: TEST_ONLY verification key is not allowed."
        )

    evidence_file = (
        EVIDENCE_DIR
        / f"{order_id}_trusted_evidence.json"
    )

    provenance_file = (
        EVIDENCE_DIR
        / f"{order_id}_trusted_provenance.json"
    )

    if not evidence_file.exists():
        raise TrustedGoldGateViolation(
            f"TRUSTED GOLD BLOCKED: evidence artifact missing: {evidence_file}"
        )

    if not provenance_file.exists():
        raise TrustedGoldGateViolation(
            f"TRUSTED GOLD BLOCKED: provenance artifact missing: {provenance_file}"
        )

    try:
        evidence = json.loads(
            evidence_file.read_text(encoding="utf-8")
        )
        provenance = json.loads(
            provenance_file.read_text(encoding="utf-8")
        )
    except Exception as exc:
        raise TrustedGoldGateViolation(
            f"TRUSTED GOLD BLOCKED: invalid JSON artifact: {exc}"
        )

    required_evidence = {
        "order_id",
        "amount_kzt",
        "transaction_id",
        "source",
        "external_reference",
        "source_timestamp",
        "authentication_method",
        "trusted_payload_hash",
        "authenticated_payload",
        "source_signature",
        "signature_algorithm",
        "proof_hash",
    }

    missing = sorted(required_evidence - set(evidence))
    if missing:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: evidence missing fields: "
            + ", ".join(missing)
        )

    required_provenance = {
        "order_id",
        "amount_kzt",
        "transaction_id",
        "source",
        "external_reference",
        "source_timestamp",
        "authentication_method",
        "trusted_payload_hash",
        "source_signature",
        "signature_algorithm",
        "provenance_hash",
    }

    missing = sorted(required_provenance - set(provenance))
    if missing:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: provenance missing fields: "
            + ", ".join(missing)
        )

    with get_conn() as conn:
        order = conn.execute(
            """
            SELECT order_id, amount_kzt, stage, evidence_ref
            FROM orders
            WHERE order_id=?
            """,
            (order_id,),
        ).fetchone()

        if not order:
            raise TrustedGoldGateViolation(
                f"TRUSTED GOLD BLOCKED: order not found: {order_id}"
            )

        evidence_row = conn.execute(
            """
            SELECT id, order_id, rrn_or_hash, amount_kzt
            FROM evidence_records
            WHERE order_id=?
            ORDER BY id DESC
            LIMIT 1
            """,
            (order_id,),
        ).fetchone()

        provenance_row = conn.execute(
            """
            SELECT order_id, evidence_id, provenance_type, provenance_ref
            FROM provenance_records
            WHERE order_id=?
            """,
            (order_id,),
        ).fetchone()

    if order["stage"] != "PROVENANCE_VERIFIED":
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: order must be "
            f"PROVENANCE_VERIFIED, got {order['stage']}."
        )

    if not evidence_row:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: DB evidence record missing."
        )

    if not provenance_row:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: DB provenance record missing."
        )

    if evidence["order_id"] != order_id:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: evidence order mismatch."
        )

    if provenance["order_id"] != order_id:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: provenance order mismatch."
        )

    if float(evidence["amount_kzt"]) != float(order["amount_kzt"]):
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: evidence amount mismatch."
        )

    if float(provenance["amount_kzt"]) != float(order["amount_kzt"]):
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: provenance amount mismatch."
        )

    if evidence["transaction_id"] != provenance["transaction_id"]:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: transaction mismatch."
        )

    if evidence["transaction_id"] != evidence_row["rrn_or_hash"]:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: DB evidence transaction mismatch."
        )

    if evidence["trusted_payload_hash"] != provenance["trusted_payload_hash"]:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: trusted payload hash mismatch."
        )

    if evidence["source_signature"] != provenance["source_signature"]:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: source signature mismatch."
        )

    if evidence["signature_algorithm"] != provenance["signature_algorithm"]:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: signature algorithm mismatch."
        )

    if evidence["external_reference"] != provenance["external_reference"]:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: external reference mismatch."
        )

    if evidence["source_timestamp"] != provenance["source_timestamp"]:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: source timestamp mismatch."
        )

    payload = evidence["authenticated_payload"]

    if not isinstance(payload, dict):
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: authenticated_payload is not an object."
        )

    calculated_payload_hash = _payload_hash(payload)

    if calculated_payload_hash != evidence["trusted_payload_hash"]:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: authenticated payload hash mismatch."
        )

    for field in (
        "order_id",
        "amount_kzt",
        "transaction_id",
        "source",
        "external_reference",
        "source_timestamp",
        "authentication_method",
    ):
        if payload.get(field) != evidence[field]:
            raise TrustedGoldGateViolation(
                f"TRUSTED GOLD BLOCKED: payload field mismatch: {field}"
            )

    _verify_signature(
        payload,
        evidence["source_signature"],
        evidence["signature_algorithm"],
        verification_key,
    )

    if provenance_row["evidence_id"] != evidence_row["id"]:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: provenance does not reference "
            "the current evidence record."
        )

    if order["evidence_ref"] != evidence_row["rrn_or_hash"]:
        raise TrustedGoldGateViolation(
            "TRUSTED GOLD BLOCKED: order evidence_ref mismatch."
        )

    return {
        "gold_status": "TRUSTED_GOLD_ESTABLISHED",
        "order_id": order_id,
        "stage": order["stage"],
        "evidence_id": evidence_row["id"],
        "transaction_id": evidence["transaction_id"],
        "source": evidence["source"],
        "external_reference": evidence["external_reference"],
        "authentication_method": evidence["authentication_method"],
        "trusted_payload_hash": evidence["trusted_payload_hash"],
        "signature_verified": True,
        "verifier": verifier,
        "test_key": verification_key == "TEST_ONLY_TCH20_KEY",
    }
