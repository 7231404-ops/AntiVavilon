from pathlib import Path
import hashlib
import json
from typing import Any

from .independent_source import (
    normalize_independent_payment,
    IndependentPayment,
    IndependentSourceBlocked,
)
from .evidence_gate import StateMachine, EvidenceGateViolation


class IngressBlocked(Exception):
    pass


BASE_DIR = Path(__file__).resolve().parent.parent
EVIDENCE_DIR = BASE_DIR / "evidence"


def _canonical_hash(payload: dict[str, Any], hash_field: str) -> str:
    hash_payload = dict(payload)
    hash_payload.pop(hash_field, None)

    canonical = json.dumps(
        hash_payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    return hashlib.sha256(canonical).hexdigest().upper()


def process_independent_payment(
    raw_payload: dict[str, Any],
    verifier_id: str,
) -> dict[str, Any]:
    """
    Independent Ingress v1.

    Цепочка:
        raw payload
          -> normalize_independent_payment()
          -> Evidence Gate
          -> Provenance Gate
          -> PROVENANCE_VERIFIED

    ВАЖНО:
    - PAID здесь НЕ устанавливается.
    - GOLD здесь НЕ устанавливается.
    - SQLite schema напрямую НЕ изменяется.
    - Synthetic source отсекается нормализатором ДО записи Evidence.
    """

    # ---------------------------------------------------------
    # 1. Жёсткая нормализация независимого источника.
    # ---------------------------------------------------------
    try:
        payment: IndependentPayment = normalize_independent_payment(
            raw_payload
        )
    except IndependentSourceBlocked as exc:
        raise IngressBlocked(str(exc)) from exc

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------------------
    # 2. Проверяем существование заказа и сумму ДО создания
    #    каких-либо артефактов.
    # ---------------------------------------------------------
    from .db import get_conn

    with get_conn() as conn:
        order = conn.execute(
            """
            SELECT order_id, amount_kzt, stage
            FROM orders
            WHERE order_id=?
            """,
            (payment.order_id,),
        ).fetchone()

    if not order:
        raise IngressBlocked(
            f"INGRESS BLOCKED: заказ {payment.order_id} не найден."
        )

    if abs(float(order["amount_kzt"]) - float(payment.amount_kzt)) > 0.001:
        raise IngressBlocked(
            "INGRESS BLOCKED: несовпадение суммы "
            f"заказа ({order['amount_kzt']}) и "
            f"независимого платежа ({payment.amount_kzt})."
        )

    # ---------------------------------------------------------
    # 3. Формируем Evidence для существующего Evidence Gate.
    #
    #    Важный момент:
    #    proof_hash считается именно StateMachine.verify_and_close().
    # ---------------------------------------------------------
    evidence = {
        "order_id": payment.order_id,
        "amount_kzt": payment.amount_kzt,
        "transaction_id": payment.transaction_id,
        "source": payment.source,
    }

    evidence["proof_hash"] = _canonical_hash(
        evidence,
        "proof_hash",
    )

    evidence_file = (
        EVIDENCE_DIR
        / f"{payment.order_id}_ingress_evidence.json"
    )

    evidence_file.write_text(
        json.dumps(
            evidence,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # ---------------------------------------------------------
    # 4. Проходим существующий Evidence Gate.
    # ---------------------------------------------------------
    try:
        evidence_result = StateMachine.verify_and_close(
            payment.order_id,
            str(evidence_file),
            verifier_id,
        )
    except EvidenceGateViolation as exc:
        raise IngressBlocked(
            f"INGRESS BLOCKED at Evidence Gate: {exc}"
        ) from exc

    # ---------------------------------------------------------
    # 5. Формируем Provenance для существующего Provenance Gate.
    #
    #    transaction_id намеренно тот же:
    #    verify_provenance() обязан связать его с Evidence.
    # ---------------------------------------------------------
    provenance = {
        "order_id": payment.order_id,
        "amount_kzt": payment.amount_kzt,
        "transaction_id": payment.transaction_id,
        "source": payment.source,
    }

    provenance["provenance_hash"] = _canonical_hash(
        provenance,
        "provenance_hash",
    )

    provenance_file = (
        EVIDENCE_DIR
        / f"{payment.order_id}_ingress_provenance.json"
    )

    provenance_file.write_text(
        json.dumps(
            provenance,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # ---------------------------------------------------------
    # 6. Проходим существующий Provenance Gate.
    # ---------------------------------------------------------
    try:
        provenance_result = StateMachine.verify_provenance(
            payment.order_id,
            str(provenance_file),
            verifier_id,
        )
    except EvidenceGateViolation as exc:
        raise IngressBlocked(
            f"INGRESS BLOCKED at Provenance Gate: {exc}"
        ) from exc

    # ---------------------------------------------------------
    # 7. Никакого close_paid().
    #    Ingress только доводит заказ до PROVENANCE_VERIFIED.
    # ---------------------------------------------------------
    return {
        "order_id": payment.order_id,
        "stage": provenance_result["stage"],
        "source": payment.source,
        "transaction_id": payment.transaction_id,
        "external_reference": payment.external_reference,
        "evidence_id": evidence_result["evidence_id"],
        "proof_hash": evidence_result["proof_hash"],
        "provenance_ref": provenance_result["provenance_ref"],
        "evidence_file": str(evidence_file),
        "provenance_file": str(provenance_file),
    }


# =========================================================
# TRUSTED INGRESS v1
# =========================================================

from .trusted_source import TrustedPayment


def process_trusted_payment(
    payment: TrustedPayment,
    verifier_id: str,
) -> dict[str, Any]:
    """
    Trusted Ingress v1.

    Принимает ТОЛЬКО уже аутентифицированный TrustedPayment.

    Важно:
    - PAID здесь НЕ устанавливается.
    - GOLD здесь НЕ устанавливается.
    - SQLite schema напрямую НЕ изменяется.
    - signature/authentication metadata сохраняются
      в физическом Trusted Evidence Artifact.
    """

    if not isinstance(payment, TrustedPayment):
        raise IngressBlocked(
            "TRUSTED INGRESS BLOCKED: "
            "ожидался TrustedPayment."
        )

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    # -----------------------------------------------------
    # 1. Проверяем заказ и сумму.
    # -----------------------------------------------------

    from .db import get_conn

    with get_conn() as conn:
        order = conn.execute(
            """
            SELECT order_id, amount_kzt, stage
            FROM orders
            WHERE order_id=?
            """,
            (payment.order_id,),
        ).fetchone()

    if not order:
        raise IngressBlocked(
            f"TRUSTED INGRESS BLOCKED: "
            f"заказ {payment.order_id} не найден."
        )

    if abs(
        float(order["amount_kzt"])
        - float(payment.amount_kzt)
    ) > 0.001:
        raise IngressBlocked(
            "TRUSTED INGRESS BLOCKED: "
            f"несовпадение суммы заказа "
            f"({order['amount_kzt']}) и trusted payment "
            f"({payment.amount_kzt})."
        )

    # -----------------------------------------------------
    # 2. Trusted Evidence Artifact.
    #
    # raw_response содержит исходный authenticated payload,
    # включая signature и signature_algorithm.
    # -----------------------------------------------------

    trusted_payload = dict(payment.raw_response)

    authenticated_payload = {
        k: trusted_payload[k]
        for k in sorted(trusted_payload)
        if k not in {"signature", "signature_algorithm"}
    }

    trusted_payload_hash = hashlib.sha256(
        _canonical_hash_payload_bytes(trusted_payload)
    ).hexdigest().upper()

    evidence = {
        "order_id": payment.order_id,
        "amount_kzt": payment.amount_kzt,
        "transaction_id": payment.transaction_id,
        "source": payment.source,
        "external_reference": payment.external_reference,
        "source_timestamp": payment.source_timestamp,
        "authentication_method": payment.authentication_method,
        "trusted_payload_hash": trusted_payload_hash,
        "authenticated_payload": authenticated_payload,
        "source_signature": str(
            trusted_payload.get("signature", "")
        ),
        "signature_algorithm": str(
            trusted_payload.get(
                "signature_algorithm",
                "",
            )
        ),
    }

    evidence["proof_hash"] = _canonical_hash(
        evidence,
        "proof_hash",
    )

    evidence_file = (
        EVIDENCE_DIR
        / f"{payment.order_id}_trusted_evidence.json"
    )

    evidence_file.write_text(
        json.dumps(
            evidence,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # -----------------------------------------------------
    # 3. Existing Evidence Gate.
    # -----------------------------------------------------

    try:
        evidence_result = StateMachine.verify_and_close(
            payment.order_id,
            str(evidence_file),
            verifier_id,
        )
    except EvidenceGateViolation as exc:
        raise IngressBlocked(
            f"TRUSTED INGRESS BLOCKED at Evidence Gate: {exc}"
        ) from exc

    # -----------------------------------------------------
    # 4. Trusted Provenance Artifact.
    # -----------------------------------------------------

    provenance = {
        "order_id": payment.order_id,
        "amount_kzt": payment.amount_kzt,
        "transaction_id": payment.transaction_id,
        "source": payment.source,
        "external_reference": payment.external_reference,
        "source_timestamp": payment.source_timestamp,
        "authentication_method": payment.authentication_method,
        "trusted_payload_hash": trusted_payload_hash,
        "source_signature": str(
            trusted_payload.get("signature", "")
        ),
        "signature_algorithm": str(
            trusted_payload.get(
                "signature_algorithm",
                "",
            )
        ),
    }

    provenance["provenance_hash"] = _canonical_hash(
        provenance,
        "provenance_hash",
    )

    provenance_file = (
        EVIDENCE_DIR
        / f"{payment.order_id}_trusted_provenance.json"
    )

    provenance_file.write_text(
        json.dumps(
            provenance,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # -----------------------------------------------------
    # 5. Existing Provenance Gate.
    # -----------------------------------------------------

    try:
        provenance_result = (
            StateMachine.verify_provenance(
                payment.order_id,
                str(provenance_file),
                verifier_id,
            )
        )
    except EvidenceGateViolation as exc:
        raise IngressBlocked(
            f"TRUSTED INGRESS BLOCKED at Provenance Gate: {exc}"
        ) from exc

    return {
        "order_id": payment.order_id,
        "stage": provenance_result["stage"],
        "source": payment.source,
        "transaction_id": payment.transaction_id,
        "external_reference": payment.external_reference,
        "authentication_method": payment.authentication_method,
        "trusted_payload_hash": trusted_payload_hash,
        "source_signature_present": bool(
            str(trusted_payload.get("signature", "")).strip()
        ),
        "evidence_id": evidence_result["evidence_id"],
        "proof_hash": evidence_result["proof_hash"],
        "provenance_ref": provenance_result["provenance_ref"],
        "evidence_file": str(evidence_file),
        "provenance_file": str(provenance_file),
    }


def _canonical_hash_payload_bytes(
    payload: dict[str, Any],
) -> bytes:
    """
    Canonical representation for the authenticated
    Trusted Adapter response.

    Signature fields are preserved in the artifact,
    but excluded from this payload hash so the hash
    represents the signed business payload.
    """

    canonical_payload = {
        k: payload[k]
        for k in sorted(payload)
        if k not in {
            "signature",
            "signature_algorithm",
        }
    }

    return json.dumps(
        canonical_payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
