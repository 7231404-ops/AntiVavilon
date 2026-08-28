import unittest

from commerce_status_bridge import merch_status_text


class CommerceStatusTest(unittest.TestCase):
    def test_unverified_status_has_no_fake_inventory(self):
        result = merch_status_text()

        self.assertIn("⚪ НЕ ПОДТВЕРЖДЕНО", result)
        self.assertIn("API Gumroad не настроен", result)
        self.assertNotIn("Шлюз активен", result)
        self.assertNotIn("Инженерные худи", result)
        self.assertNotIn("Anti-Vavilon", result)


if __name__ == "__main__":
    unittest.main()
