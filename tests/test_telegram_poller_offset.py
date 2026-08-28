import unittest
from unittest.mock import MagicMock
from pathlib import Path
import tempfile

from core.interfaces.telegram_poller import TelegramPoller


class TestTelegramPollerOffset(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.offset_file = Path(self.temp_dir.name) / "offset.txt"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_handle_update_updates_offset(self):
        bridge = MagicMock()
        bridge.handle_message.return_value = {
            "comm_id": "test-comm",
            "verification_result": "PASS",
            "reply": "✅ OK",
        }
        poller = TelegramPoller(token="test-token", bridge=bridge, offset_file=str(self.offset_file))
        poller.send_message = MagicMock()

        self.assertEqual(poller.offset, 0)

        update = {
            "update_id": 1,
            "message": {
                "chat": {"id": 123},
                "text": "Привет"
            }
        }
        poller.handle_update(update)

        self.assertEqual(poller.offset, 2)
        self.assertTrue(self.offset_file.exists())
        self.assertEqual(self.offset_file.read_text().strip(), "2")

    def test_load_offset_on_init(self):
        self.offset_file.write_text("5", encoding="utf-8")
        bridge = MagicMock()
        poller = TelegramPoller(token="test-token", bridge=bridge, offset_file=str(self.offset_file))
        self.assertEqual(poller.offset, 5)


if __name__ == "__main__":
    unittest.main()
