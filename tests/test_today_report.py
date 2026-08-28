import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path

from today_bridge import today_report_text


class TodayReportTest(unittest.TestCase):
    def setUp(self):
        handle = tempfile.NamedTemporaryFile(
            suffix=".db",
            delete=False,
        )
        handle.close()
        self.db = Path(handle.name)

        with sqlite3.connect(self.db) as conn:
            conn.execute("""
                CREATE TABLE pipeline (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    client TEXT NOT NULL,
                    product TEXT NOT NULL,
                    stage TEXT NOT NULL,
                    potential REAL NOT NULL,
                    next_step TEXT NOT NULL
                )
            """)

    def tearDown(self):
        self.db.unlink(missing_ok=True)

    def insert(self, client, stage, potential, next_step):
        with sqlite3.connect(self.db) as conn:
            conn.execute(
                """
                INSERT INTO pipeline
                (client, product, stage, potential, next_step)
                VALUES (?, 'Тест', ?, ?, ?)
                """,
                (client, stage, potential, next_step),
            )

    def test_closed_is_excluded(self):
        self.insert(
            "Закрытый проект",
            "closed",
            65000000,
            "Ничего не делать",
        )
        result = today_report_text(self.db)
        self.assertNotIn("Закрытый проект", result)
        self.assertNotIn("65 000 000", result)

    def test_waiting_is_not_an_action(self):
        self.insert(
            "Костанай-Транс",
            "contacted",
            15000000,
            "Ожидать ответ. Повторный контакт 31.07.2026.",
        )
        result = today_report_text(
            self.db,
            report_date=date(2026, 7, 30),
        )
        self.assertIn("ОЖИДАНИЕ ВНЕШНЕГО ОТВЕТА", result)
        self.assertIn("31.07.2026", result)
        self.assertNotIn("1 ДЕЙСТВИЕ", result)

    def test_waiting_becomes_action_on_planned_date(self):
        self.insert(
            "Костанай-Транс",
            "contacted",
            15000000,
            (
                "Запрос отправлен 29.07.2026. "
                "Ожидать ответ. "
                "Повторный контакт 31.07.2026."
            ),
        )

        result = today_report_text(
            self.db,
            report_date=date(2026, 7, 31),
        )

        self.assertIn("СЕГОДНЯ: 1 ДЕЙСТВИЕ", result)
        self.assertIn("Начать с: Костанай-Транс", result)
        self.assertNotIn(
            "ОЖИДАНИЕ ВНЕШНЕГО ОТВЕТА",
            result,
        )


if __name__ == "__main__":
    unittest.main()
