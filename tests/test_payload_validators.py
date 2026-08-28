import unittest

from core.events.payload_validators import validate_payload, is_payload_valid


class TestPayloadValidators(unittest.TestCase):

    def test_valid_comm_received(self):
        payload = {
            "comm_id": "123e4567-e89b-12d3-a456-426614174000",
            "source": "telegram",
            "text": "Привет, A18"
        }
        self.assertTrue(is_payload_valid("COMM.RECEIVED", payload))
        self.assertEqual(validate_payload("COMM.RECEIVED", payload), [])

    def test_missing_field(self):
        payload = {
            "comm_id": "123e4567-e89b-12d3-a456-426614174000",
            "source": "telegram"
            # отсутствует text
        }
        errors = validate_payload("COMM.RECEIVED", payload)
        self.assertIn("Missing required field: text", errors)

    def test_empty_string_field(self):
        payload = {
            "comm_id": "123e4567-e89b-12d3-a456-426614174000",
            "source": "telegram",
            "text": "   "
        }
        errors = validate_payload("COMM.RECEIVED", payload)
        self.assertTrue(any("must be a non-empty string" in e for e in errors))

    def test_valid_task_completed(self):
        payload = {"task_id": "task-001"}
        self.assertTrue(is_payload_valid("TASK.COMPLETED", payload))

    def test_unknown_event_type(self):
        errors = validate_payload("UNKNOWN.EVENT", {"any": "thing"})
        self.assertTrue(any("Unknown event type" in e for e in errors))


if __name__ == '__main__':
    unittest.main()
