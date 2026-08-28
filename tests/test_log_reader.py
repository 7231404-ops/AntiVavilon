import unittest
from pathlib import Path

from core.observability.logger import log_event, LOG_PATH
from core.observability.reader import get_recent_logs


class TestLogReader(unittest.TestCase):

    def setUp(self):
        # Очистим лог перед тестом, чтобы не зависеть от старых данных
        if LOG_PATH.exists():
            LOG_PATH.unlink()

    def test_get_recent_logs_returns_records(self):
        # Запишем три тестовых события
        for i in range(3):
            log_event(
                event_type="TEST_EVENT",
                payload={"index": i},
                correlation_id=f"corr-{i}",
                causation_id=f"cause-{i}",
            )

        logs = get_recent_logs(limit=2)
        self.assertEqual(len(logs), 2)
        # Новые записи в начале (обратный порядок)
        self.assertEqual(logs[0]["payload"]["index"], 2)
        self.assertEqual(logs[1]["payload"]["index"], 1)

        self.assertIn("event_type", logs[0])
        self.assertEqual(logs[0]["event_type"], "TEST_EVENT")

    def test_get_recent_logs_no_file(self):
        if LOG_PATH.exists():
            LOG_PATH.unlink()
        logs = get_recent_logs()
        self.assertEqual(logs, [])


if __name__ == "__main__":
    unittest.main()
