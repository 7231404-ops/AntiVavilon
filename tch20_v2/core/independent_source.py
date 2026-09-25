from dataclasses import dataclass
from typing import Any


class IndependentSourceBlocked(Exception):
    pass


APPROVED_SOURCES = {
    "bank_api",
    "bank_statement",
    "bank_confirmation",
    "payment_processor",
}


@dataclass(frozen=True)
class IndependentPayment:
    order_id: str
    amount_kzt: int
    transaction_id: str
    source: str
    external_reference: str
    raw_evidence: dict[str, Any]


def normalize_independent_payment(data: dict[str, Any]) -> IndependentPayment:
    required = {
        "order_id",
        "amount_kzt",
        "transaction_id",
        "source",
        "external_reference",
    }

    missing = required - set(data)
    if missing:
        raise IndependentSourceBlocked(
            f"INDEPENDENT SOURCE BLOCKED: missing fields: "
            f"{', '.join(sorted(missing))}"
        )

    source = str(data["source"])

    if source not in APPROVED_SOURCES:
        raise IndependentSourceBlocked(
            f"INDEPENDENT SOURCE BLOCKED: "
            f"source '{source}' не разрешён."
        )

    if not str(data["transaction_id"]).strip():
        raise IndependentSourceBlocked(
            "INDEPENDENT SOURCE BLOCKED: transaction_id пуст."
        )

    if not str(data["external_reference"]).strip():
        raise IndependentSourceBlocked(
            "INDEPENDENT SOURCE BLOCKED: external_reference пуст."
        )

    try:
        amount = int(data["amount_kzt"])
    except (TypeError, ValueError):
        raise IndependentSourceBlocked(
            "INDEPENDENT SOURCE BLOCKED: amount_kzt не является целым числом."
        )

    if amount <= 0:
        raise IndependentSourceBlocked(
            "INDEPENDENT SOURCE BLOCKED: amount_kzt должен быть > 0."
        )

    return IndependentPayment(
        order_id=str(data["order_id"]),
        amount_kzt=amount,
        transaction_id=str(data["transaction_id"]),
        source=source,
        external_reference=str(data["external_reference"]),
        raw_evidence=dict(data),
    )
