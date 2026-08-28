import unittest
from unittest.mock import MagicMock
from core.interfaces.telegram_poller import TelegramPoller


class TestTelegramPoller(unittest.TestCase):

    def test_handle_update_calls_bridge_and_sends_reply(self):
        # Создаём poller с поддельным bridge и без реального токена
        bridge = MagicMock()
        bridge.handle_message.return_value = {
            "comm_id": "test-comm",
            "verification_result": "PASS",
            "reply": "✅ Задача выполнена",
        }

        poller = TelegramPoller(token="test-token", bridge=bridge)
        # Переопределяем send_message, чтобы не делать реальный вызов
        poller.send_message = MagicMock()

        update = {
            "update_id": 123,
            "message": {
                "chat": {"id": 456},
                "text": "Привет"
            }
        }

        result = poller.handle_update(update)

        self.assertIsNotNone(result)
        self.assertEqual(result["chat_id"], 456)
        self.assertEqual(result["verification_result"], "PASS")
        bridge.handle_message.assert_called_once_with("Привет", source="telegram")
        poller.send_message.assert_called_once_with(456, "✅ Задача выполнена")

    def test_handle_update_skips_non_text_messages(self):
        bridge = MagicMock()
        poller = TelegramPoller(token="test-token", bridge=bridge)
        poller.send_message = MagicMock()

        update = {
            "update_id": 124,
            "message": {
                "chat": {"id": 789},
                "text": None,
                "photo": []
            }
        }

        result = poller.handle_update(update)
        self.assertIsNone(result)
        bridge.handle_message.assert_not_called()
        poller.send_message.assert_not_called()


if __name__ == "__main__":
    unittest.main()
