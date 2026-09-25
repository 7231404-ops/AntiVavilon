from telegram_tch20_v2.dispatcher import TelegramDispatcher
from telegram_tch20_v2.policy import TelegramAction


dispatcher = TelegramDispatcher()


def test_payment_claim():
    result = dispatcher.dispatch(TelegramAction.PAYMENT_CLAIM)

    assert result["accepted"] is True
    assert result["result"] == "PAYMENT_PENDING_VERIFICATION"


def test_receipt():
    result = dispatcher.dispatch(TelegramAction.RECEIPT_SUBMITTED)

    assert result["accepted"] is True
    assert result["result"] == "PAYMENT_PENDING_VERIFICATION"


def test_paid_blocked():
    result = dispatcher.dispatch(TelegramAction.PAID_REQUEST)

    assert result["accepted"] is False
    assert result["result"] == "BLOCKED"


def test_act_blocked():
    result = dispatcher.dispatch(TelegramAction.ACT_REQUEST)

    assert result["accepted"] is False
    assert result["result"] == "BLOCKED"


def test_gold_blocked():
    result = dispatcher.dispatch(TelegramAction.GOLD_REQUEST)

    assert result["accepted"] is False
    assert result["result"] == "BLOCKED"
