"""
Narrow payment-claim boundary.

This module exposes ONLY the non-treasury payment claim transition:

INVOICE_ISSUED
    ->
PAYMENT_PENDING_VERIFICATION

It does NOT establish:
- PAID
- GOLD
- TRUSTED_GOLD
- ACT

Telegram may use this facade.
"""

from .evidence_gate import StateMachine, EvidenceGateViolation


def submit_payment_claim(order_id: str, message: str) -> dict:
    """
    Submit a payment claim.

    This is a claim only.
    It does not verify payment and cannot establish PAID.
    """
    StateMachine.claim_payment(
        str(order_id),
        str(message),
    )

    return {
        "order_id": str(order_id),
        "stage": "PAYMENT_PENDING_VERIFICATION",
    }


__all__ = [
    "submit_payment_claim",
    "EvidenceGateViolation",
]
