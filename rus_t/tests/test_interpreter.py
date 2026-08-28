import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from interpreter import Truth, execute, rus_and, rus_not, rus_or


class RusTTests(unittest.TestCase):
    def test_and(self):
        self.assertIs(
            rus_and(Truth.TRUE, Truth.UNKNOWN),
            Truth.UNKNOWN,
        )

    def test_or(self):
        self.assertIs(
            rus_or(Truth.FALSE, Truth.UNKNOWN),
            Truth.UNKNOWN,
        )

    def test_not(self):
        self.assertIs(
            rus_not(Truth.UNKNOWN),
            Truth.UNKNOWN,
        )

    def test_program(self):
        source = """
        ПУСТЬ документы = ИСТИНА
        ПУСТЬ личность = НЕИЗВЕСТНО
        ПУСТЬ решение = документы И личность
        ПЕЧАТЬ решение
        """

        output = io.StringIO()

        with redirect_stdout(output):
            variables = execute(source)

        self.assertIs(variables["решение"], Truth.UNKNOWN)
        self.assertEqual(output.getvalue().strip(), "НЕИЗВЕСТНО")


if __name__ == "__main__":
    unittest.main()
