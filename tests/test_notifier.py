import unittest
from unittest.mock import patch, MagicMock
import os

from core.observability import notifier


class TestNotifier(unittest.TestCase):

    @patch('core.observability.notifier.log_event')
    def test_disabled_by_default(self, mock_log):
        notifier.notify_workflow_result({"comm_id": "test", "task_closed": True})
        mock_log.assert_called_once()
        self.assertFalse(mock_log.call_args is None)

    @patch('core.observability.notifier.urllib.request.urlopen')
    @patch('core.observability.notifier.log_event')
    def test_telegram_webhook_sends(self, mock_log, mock_urlopen):
        os.environ['A18_WEBHOOK_ENABLED'] = '1'
        os.environ['A18_TELEGRAM_BOT_TOKEN'] = 'test-token'
        os.environ['A18_TELEGRAM_CHAT_ID'] = '123456'

        mock_resp = MagicMock()
        mock_resp.status = 200
        mock_urlopen.return_value.__enter__.return_value = mock_resp

        notifier.notify_workflow_result({"comm_id": "test", "task_closed": True})

        self.assertTrue(mock_urlopen.called)

        # Чистим окружение
        del os.environ['A18_WEBHOOK_ENABLED']
        del os.environ['A18_TELEGRAM_BOT_TOKEN']
        del os.environ['A18_TELEGRAM_CHAT_ID']

    @patch('core.observability.notifier.log_event')
    def test_misconfigured_webhook(self, mock_log):
        os.environ['A18_WEBHOOK_ENABLED'] = '1'
        os.environ.pop('A18_TELEGRAM_BOT_TOKEN', None)
        os.environ.pop('A18_TELEGRAM_CHAT_ID', None)
        notifier.notify_workflow_result({"comm_id": "test", "task_closed": False})
        self.assertTrue(mock_log.called)
        os.environ.pop('A18_WEBHOOK_ENABLED', None)


if __name__ == "__main__":
    unittest.main()
