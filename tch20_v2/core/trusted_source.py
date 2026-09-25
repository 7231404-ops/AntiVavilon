from dataclasses import dataclass
from typing import Any


class TrustedSourceBlocked(Exception):
    pass


APPROVED_TRUSTED_SOURCES = {
    "bank_api",
    "payment_processor",
}


@dataclass(frozen=True)
class TrustedPayment:
    order_id: str
    amount_kzt: int
    transaction_id: str
    source: str
    external_reference: str
    source_timestamp: str
    authentication_method: str
    raw_response: dict[str, Any]


def normalize_trusted_payment(data: dict[str, Any]) -> TrustedPayment:
    required = {
        "order_id",
        "amount_kzt",
        "transaction_id",
        "source",
        "external_reference",
        "source_timestamp",
        "authentication_method",
    }

    missing = required - set(data)
    if missing:
        raise TrustedSourceBlocked(
            "TRUSTED SOURCE BLOCKED: missing fields: "
            + ", ".join(sorted(missing))
        )

    source = str(data["source"]).strip()

    if source not in APPROVED_TRUSTED_SOURCES:
        raise TrustedSourceBlocked(
            f"TRUSTED SOURCE BLOCKED: source '{source}' "
            "не входит в approved trusted sources."
        )

    try:
        amount = int(data["amount_kzt"])
    except (TypeError, ValueError):
        raise TrustedSourceBlocked(
            "TRUSTED SOURCE BLOCKED: amount_kzt должен быть integer."
        )

    if amount <= 0:
        raise TrustedSourceBlocked(
            "TRUSTED SOURCE BLOCKED: amount_kzt должен быть > 0."
        )

    for field in (
        "order_id",
        "transaction_id",
        "external_reference",
        "source_timestamp",
        "authentication_method",
    ):
        if not str(data[field]).strip():
            raise TrustedSourceBlocked(
                f"TRUSTED SOURCE BLOCKED: {field} пуст."
            )

    authentication_method = str(
        data["authentication_method"]
    ).strip()

    if authentication_method in {
        "local_fixture",
        "synthetic",
        "manual",
        "self_asserted",
    }:
        raise TrustedSourceBlocked(
            "TRUSTED SOURCE BLOCKED: "
            "authentication_method не является доверенным."
        )

    return TrustedPayment(
        order_id=str(data["order_id"]),
        amount_kzt=amount,
        transaction_id=str(data["transaction_id"]),
        source=source,
        external_reference=str(data["external_reference"]),
        source_timestamp=str(data["source_timestamp"]),
        authentication_method=authentication_method,
        raw_response=dict(data),
    )
