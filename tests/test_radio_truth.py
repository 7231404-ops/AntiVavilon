import unittest

from radio_health_bridge import evaluate_radio


class RadioTruthTest(unittest.TestCase):

    def test_radio_is_online_when_local_relay_is_operational(self):
        result = evaluate_radio()

        self.assertTrue(
            result["summary"].startswith("ONLINE")
        )

        self.assertIn(
            "ICECAST: RUNNING 🟢",
            result["report"]
        )

        self.assertIn(
            "RELAY: RUNNING 🟢",
            result["report"]
        )

        self.assertIn(
            "/live HTTP: 200",
            result["report"]
        )

        self.assertIn(
            "STREAM: VERIFIED 🟢",
            result["report"]
        )

    def test_archive_integrity_is_verified(self):
        result = evaluate_radio()

        self.assertIn(
            "TRACKS: 5/5",
            result["report"]
        )

        self.assertIn(
            "REFERENCE_MATCH: YES",
            result["report"]
        )

        self.assertIn(
            "DECODER: 5/5 READABLE",
            result["report"]
        )

        self.assertIn(
            "ARCHIVE: VERIFIED 🟢",
            result["report"]
        )


if __name__ == "__main__":
    unittest.main()
