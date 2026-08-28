import sqlite3
import tempfile
import unittest
from pathlib import Path

import fuel_bot_bridge


class FuelRiskStatusTest(unittest.TestCase):
    def setUp(self):
        handle = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        handle.close()
        self.db_path = Path(handle.name)

        with sqlite3.connect(self.db_path) as conn:
            conn.executescript("""
                CREATE TABLE gsm_inventory (
                    fuel_type TEXT,
                    location TEXT,
                    volume_liters REAL
                );
                CREATE TABLE gsm_movements (
                    id INTEGER PRIMARY KEY
                );
                CREATE TABLE fuel_finance (
                    deal_id TEXT,
                    debt_amount REAL,
                    risk_level TEXT
                );
                CREATE TABLE logistics_grid (
                    id INTEGER PRIMARY KEY,
                    driver_name TEXT,
                    truck_plate TEXT,
                    route_status TEXT,
                    destination TEXT
                );
            """)

        self.original_db_path = fuel_bot_bridge.DB_PATH
        fuel_bot_bridge.DB_PATH = self.db_path

    def tearDown(self):
        fuel_bot_bridge.DB_PATH = self.original_db_path
        self.db_path.unlink(missing_ok=True)

    def test_empty_sources_are_not_evaluated(self):
        result = fuel_bot_bridge.fuel_risk_text()
        self.assertIn(
            "⚪ РИСКИ НЕ ОЦЕНЕНЫ — НЕТ ДАННЫХ",
            result,
        )
        self.assertNotIn("🟢 Активных рисков", result)

    def test_real_clean_data_can_be_green(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO gsm_inventory
                    (fuel_type, location, volume_liters)
                VALUES (?, ?, ?)
                """,
                ("ДТ", "Основной склад", 10000),
            )

        result = fuel_bot_bridge.fuel_risk_text(threshold=5000)
        self.assertIn("🟢 Активных рисков не обнаружено.", result)


if __name__ == "__main__":
    unittest.main()
