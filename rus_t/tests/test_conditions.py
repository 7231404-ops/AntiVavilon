import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from interpreter import execute


def run_program(value):
    source = f"""
    ПУСТЬ решение = {value}

    ЕСЛИ решение
        ПЕЧАТЬ ИСТИНА
    ПРИ НЕИЗВЕСТНО
        ПЕЧАТЬ НЕИЗВЕСТНО
    ИНАЧЕ
        ПЕЧАТЬ ЛОЖЬ
    КОНЕЦ
    """

    output = io.StringIO()

    with redirect_stdout(output):
        execute(source)

    return output.getvalue().strip()


class ConditionTests(unittest.TestCase):
    def test_true_branch(self):
        self.assertEqual(
            run_program("ИСТИНА"),
            "ИСТИНА",
        )

    def test_unknown_branch(self):
        self.assertEqual(
            run_program("НЕИЗВЕСТНО"),
            "НЕИЗВЕСТНО",
        )

    def test_false_branch(self):
        self.assertEqual(
            run_program("ЛОЖЬ"),
            "ЛОЖЬ",
        )

    def test_missing_end(self):
        source = """
        ПУСТЬ решение = ИСТИНА
        ЕСЛИ решение
            ПЕЧАТЬ ИСТИНА
        """

        output = io.StringIO()

        with self.assertRaises(SyntaxError):
            with redirect_stdout(output):
                execute(source)

        self.assertEqual(output.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
