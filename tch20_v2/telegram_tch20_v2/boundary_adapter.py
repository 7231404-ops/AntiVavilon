"""
Telegram -> payment claim boundary.

Telegram is an input channel, not a treasury authority.
"""

from typing import Any

from core.payment_claim import (
    EvidenceGateViolation,
    submit_payment_claim,
)

from .dispatcher import TelegramDispatcher
from .policy import TelegramAction


class TelegramBoundaryError(Exception):
    pass


class TelegramBoundaryAdapter:
    """
    Safe Telegram boundary.

    Allowed:
        PAYMENT_CLAIM
        RECEIPT_SUBMITTED

    Result:
        PAYMENT_PENDING_VERIFICATION

    Forbidden:
        PAID
        GOLD
        TRUSTED_GOLD
        ACT
    """

    ALLOWED_ACTIONS = {
        TelegramAction.PAYMENT_CLAIM,
        TelegramAction.RECEIPT_SUBMITTED,
    }

    FORBIDDEN_STAGES = {
        "PAID",
        "GOLD",
        "TRUSTED_GOLD",
        "ACT",
        "ACT_GENERATED",
    }

    def __init__(self):
        self.dispatcher = TelegramDispatcher()

    def submit_claim(
        self,
        action: TelegramAction,
        order_id: str,
        message: str,
    ) -> dict[str, Any]:

        if action not in self.ALLOWED_ACTIONS:
            raise TelegramBoundaryError(
                f"TELEGRAM BOUNDARY BLOCKED: {action.value}"
            )

        if not str(order_id).strip():
            raise TelegramBoundaryError(
                "TELEGRAM BOUNDARY BLOCKED: order_id пуст."
            )

        if not str(message).strip():
            raise TelegramBoundaryError(
                "TELEGRAM BOUNDARY BLOCKED: message пуст."
            )

        policy = self.dispatcher.dispatch(action)

        if not policy["accepted"]:
            raise TelegramBoundaryError(
                policy.get(
                    "reason",
                    "Telegram action blocked.",
                )
            )

        try:
            result = submit_payment_claim(
                str(order_id),
                str(message),
            )
        except EvidenceGateViolation as exc:
            raise TelegramBoundaryError(
                f"TELEGRAM CLAIM BLOCKED: {exc}"
            ) from exc

        stage = result.get("stage")

        if stage in self.FORBIDDEN_STAGES:
            raise TelegramBoundaryError(
                "TELEGRAM BOUNDARY INVARIANT VIOLATION: "
                f"forbidden stage {stage}"
            )

        if stage != "PAYMENT_PENDING_VERIFICATION":
            raise TelegramBoundaryError(
                "TELEGRAM BOUNDARY INVARIANT VIOLATION: "
                f"unexpected stage {stage}"
            )

        return {
            "accepted": True,
            "action": action.value,
            "order_id": str(order_id),
            "stage": stage,
        }
