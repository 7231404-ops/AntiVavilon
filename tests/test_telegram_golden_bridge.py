import unittest
import uuid
from core.interfaces.telegram_golden_bridge import TelegramGoldenBridge


class TestTelegramGoldenBridge(unittest.TestCase):

    def test_handle_message_success(self):
        bridge = TelegramGoldenBridge()
        result = bridge.handle_message("Тест интеграции")
        self.assertTrue(result["task_closed"])
        self.assertEqual(result["verification_result"], "PASS")
        self.assertIn("✅", result["reply"])

    def test_handle_message_with_fail_policy(self):
        # Если используем другую политику, которая упадёт (например, source_allowlist с неверным источником)
        bridge = TelegramGoldenBridge(verification_policy="source_allowlist")
        # source=telegram, но в GoldenWorkflow source берётся из comm_payload.source.
        # По умолчанию source="telegram". Чтобы упало, можно вручную передать source="other" через вызов handle_message? 
        # Наш handle_message фиксирует source="telegram". Значит нужно либо изменить политику на заведомо неверную.
        # Для теста неуспеха просто вызовем handle_message с политикой, которая заведомо вернёт FAIL при наших данных.
        # Но handle_message использует verification_kwargs={"expected_sha256": expected_sha}, а source_allowlist требует allowed_sources.
        # Поэтому вызовем bridge с source_allowlist без allowed_sources -> вернёт FAIL.
        bridge_allowlist = TelegramGoldenBridge(verification_policy="source_allowlist")
        result = bridge_allowlist.handle_message("Тест провала")
        self.assertFalse(result["task_closed"])
        self.assertEqual(result["verification_result"], "FAIL")
        self.assertIn("❌", result["reply"])

    def test_handle_message_uses_unique_comm_id(self):
        bridge = TelegramGoldenBridge()
        first = bridge.handle_message("Первое")
        second = bridge.handle_message("Второе")
        self.assertNotEqual(first["comm_id"], second["comm_id"])


if __name__ == "__main__":
    unittest.main()
