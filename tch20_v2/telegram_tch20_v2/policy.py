from enum import Enum


class TelegramAction(str, Enum):
    PAYMENT_CLAIM = "PAYMENT_CLAIM"
    RECEIPT_SUBMITTED = "RECEIPT_SUBMITTED"
    STATUS_REQUEST = "STATUS_REQUEST"
    PAID_REQUEST = "PAID_REQUEST"
    ACT_REQUEST = "ACT_REQUEST"
    GOLD_REQUEST = "GOLD_REQUEST"


class TelegramPolicyViolation(Exception):
    pass


def authorize_action(action: TelegramAction) -> str:
    """
    Telegram v2 policy.

    Telegram may submit a payment claim or receipt.
    Telegram MUST NOT perform treasury actions.
    """

    if action in {
        TelegramAction.PAYMENT_CLAIM,
        TelegramAction.RECEIPT_SUBMITTED,
    }:
        return "PAYMENT_PENDING_VERIFICATION"

    if action in {
        TelegramAction.PAID_REQUEST,
        TelegramAction.ACT_REQUEST,
        TelegramAction.GOLD_REQUEST,
    }:
        raise TelegramPolicyViolation(
            f"TELEGRAM TREASURY ACTION BLOCKED: {action.value}"
        )

    if action == TelegramAction.STATUS_REQUEST:
        return "READ_ONLY"

    raise TelegramPolicyViolation(
        f"TELEGRAM ACTION BLOCKED: {action.value}"
    )
