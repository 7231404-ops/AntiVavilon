import unittest

from radio_live_bridge import (
    LIVE_URL,
    STATION_LEGAL,
    STATION_NAME,
    probe_is_verified,
)


class RadioLiveTest(unittest.TestCase):
    def test_canonical_url_has_no_temporary_token(self):
        self.assertEqual(
            LIVE_URL,
            "https://stream.zeno.fm/ixpuzfvgywztv",
        )
        self.assertNotIn("?zt=", LIVE_URL)

    def test_audio_response_is_verified(self):
        self.assertTrue(
            probe_is_verified("200", "audio/mpeg", 1024)
        )

    def test_redirect_without_audio_is_not_verified(self):
        self.assertFalse(
            probe_is_verified("302", "", 0)
        )

    def test_station_identity(self):
        self.assertEqual(
            STATION_NAME,
            "Юмор FM Казахстан",
        )
        self.assertEqual(
            STATION_LEGAL,
            "ТОО «Радио-102», Темиртау",
        )
        self.assertNotIn("Эмор", STATION_NAME)


if __name__ == "__main__":
    unittest.main()
