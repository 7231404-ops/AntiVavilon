import sqlite3
import tempfile
import unittest
from pathlib import Path

import src.backup_db as backup_db


class VerifiedBackupTest(unittest.TestCase):
    def test_create_and_verify(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.db"
            backup_dir = root / "backups"

            with sqlite3.connect(source) as conn:
                conn.execute(
                    "CREATE TABLE evidence "
                    "(id INTEGER PRIMARY KEY, value TEXT)"
                )
                conn.execute(
                    "INSERT INTO evidence(value) VALUES (?)",
                    ("A18",),
                )

            original_source = backup_db.SOURCE
            original_dir = backup_db.BACKUP_DIR
            original_latest = backup_db.LATEST_JSON

            try:
                backup_db.SOURCE = source
                backup_db.BACKUP_DIR = backup_dir
                backup_db.LATEST_JSON = backup_dir / "latest.json"

                created = backup_db.create_backup()
                verified = backup_db.verify_latest()

                self.assertEqual(
                    created["sha256"],
                    verified["sha256"],
                )
                self.assertEqual(
                    created["sqlite_integrity"],
                    "ok",
                )
                self.assertTrue(
                    (backup_dir / created["backup"]).is_file()
                )
            finally:
                backup_db.SOURCE = original_source
                backup_db.BACKUP_DIR = original_dir
                backup_db.LATEST_JSON = original_latest


if __name__ == "__main__":
    unittest.main()
