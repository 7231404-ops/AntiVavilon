from telegram_tch20_v2.dispatcher import TelegramDispatcher
from telegram_tch20_v2.policy import TelegramAction


def test_payment_claim_never_becomes_paid():
    dispatcher = TelegramDispatcher()

    result = dispatcher.dispatch(TelegramAction.PAYMENT_CLAIM)

    assert result["accepted"] is True
    assert result["result"] == "PAYMENT_PENDING_VERIFICATION"
    assert result["result"] != "PAID"


def test_receipt_submission_never_becomes_paid():
    dispatcher = TelegramDispatcher()

    result = dispatcher.dispatch(TelegramAction.RECEIPT_SUBMITTED)

    assert result["accepted"] is True
    assert result["result"] == "PAYMENT_PENDING_VERIFICATION"
    assert result["result"] != "PAID"


def test_telegram_cannot_directly_create_paid_state():
    dispatcher = TelegramDispatcher()

    for action in (
        TelegramAction.PAYMENT_CLAIM,
        TelegramAction.RECEIPT_SUBMITTED,
    ):
        result = dispatcher.dispatch(action)

        assert result["accepted"] is True
        assert result["result"] not in {
            "PAID",
            "ACT_GENERATED",
            "GOLD",
        }


def test_telegram_treasury_actions_are_blocked():
    dispatcher = TelegramDispatcher()

    for action in (
        TelegramAction.PAID_REQUEST,
        TelegramAction.ACT_REQUEST,
        TelegramAction.GOLD_REQUEST,
    ):
        result = dispatcher.dispatch(action)

        assert result["accepted"] is False
        assert result["result"] == "BLOCKED"


def test_telegram_dispatch_has_no_treasury_transition():
    dispatcher = TelegramDispatcher()

    result = dispatcher.dispatch(TelegramAction.PAYMENT_CLAIM)

    # Contract-level proof:
    # Telegram ingress returns only an ingress state.
    # It must never return a treasury state.
    forbidden_states = {
        "PAID",
        "ACT",
        "ACT_GENERATED",
        "GOLD",
        "TRUSTED_GOLD",
    }

    assert result.get("result") not in forbidden_states
