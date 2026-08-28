import unittest

from safe_crossing_bridge import (
    crossing_card_text,
    crossing_memo_text,
)


class SafeCrossingTest(unittest.TestCase):
    def test_memo(self):
        result = crossing_memo_text()
        self.assertIn("БЕЗОПАСНЫЙ ПЕРЕЕЗД — 2026", result)
        self.assertIn("ТЧЭ-20 ст. Костанай", result)
        self.assertIn("15.09.2026", result)
        self.assertNotIn("[", result)

    def test_card(self):
        result = crossing_card_text()
        self.assertIn("СТОП → ОСМОТРИСЬ → УБЕДИСЬ → ПРОЕЗЖАЙ", result)
        self.assertIn("возле АвтоЦОНа", result)
        self.assertNotIn("[", result)


if __name__ == "__main__":
    unittest.main()
