import hashlib
import hmac
import json
from typing import Any

from .trusted_source import (
    TrustedPayment,
    TrustedSourceBlocked,
    normalize_trusted_payment,
)


class TrustedAdapterBlocked(Exception):
    pass


def _canonical_payload(data: dict[str, Any]) -> bytes:
    payload = {
        k: data[k]
        for k in sorted(data)
        if k not in {"signature", "signature_algorithm"}
    }

    return json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _expected_signature(
    data: dict[str, Any],
    verification_key: str,
) -> str:
    return hmac.new(
        verification_key.encode("utf-8"),
        _canonical_payload(data),
        hashlib.sha256,
    ).hexdigest().upper()


def verify_authenticated_response(
    data: dict[str, Any],
    verification_key: str,
) -> TrustedPayment:
    if not verification_key:
        raise TrustedAdapterBlocked(
            "TRUSTED ADAPTER BLOCKED: verification_key пуст."
        )

    if not str(data.get("signature", "")).strip():
        raise TrustedAdapterBlocked(
            "TRUSTED ADAPTER BLOCKED: signature отсутствует."
        )

    algorithm = str(
        data.get("signature_algorithm", "")
    ).strip().lower()

    if algorithm != "hmac-sha256":
        raise TrustedAdapterBlocked(
            "TRUSTED ADAPTER BLOCKED: "
            "неподдерживаемый signature_algorithm."
        )

    expected = _expected_signature(
        data,
        verification_key,
    )

    received = str(data["signature"]).strip().upper()

    if not hmac.compare_digest(received, expected):
        raise TrustedAdapterBlocked(
            "TRUSTED ADAPTER BLOCKED: "
            "signature verification failed."
        )

    try:
        return normalize_trusted_payment(data)
    except TrustedSourceBlocked as exc:
        raise TrustedAdapterBlocked(str(exc)) from exc
