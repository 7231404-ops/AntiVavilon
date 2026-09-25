import pytest
from unittest.mock import MagicMock
from telegram_tch20_v2.poller import TelegramPoller
from telegram_tch20_v2.policy import TelegramAction

def test_poller_blocks_treasury_requests(monkeypatch):
    poller = TelegramPoller(token="MOCK_TOKEN")
    poller.send_message = MagicMock()

    # Сообщение с попыткой форсировать PAID
    fake_msg = {
        "chat": {"id": 12345},
        "text": "/paid ORD-TEST-99"
    }

    poller.handle_message(fake_msg)

    # Проверяем, что отправлен отказ безопасности
    poller.send_message.assert_called_once()
    args, _ = poller.send_message.call_args
    assert args[0] == 12345
    assert "Запрос PAID_REQUEST отклонен" in args[1]

def test_poller_rejects_missing_order_id():
    poller = TelegramPoller(token="MOCK_TOKEN")
    poller.send_message = MagicMock()

    fake_msg = {
        "chat": {"id": 12345},
        "text": "я оплатил вчера вечером"
    }

    poller.handle_message(fake_msg)
    poller.send_message.assert_called_once()
    args, _ = poller.send_message.call_args
    assert "Укажите номер заказа" in args[1]
