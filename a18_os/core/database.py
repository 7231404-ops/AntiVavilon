import sqlite3
from contextlib import contextmanager
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB = PROJECT_ROOT / "data" / "mustang_depot.db"

class DatabaseError(Exception): pass

@contextmanager
def connect(db_path=DEFAULT_DB, read_only=False):
    path = Path(db_path).expanduser().resolve()
    if not path.exists():
        raise DatabaseError(f"База не найдена: {path}")
    conn = sqlite3.connect(f"file:{path}?mode=ro" if read_only else str(path), timeout=15, uri=read_only)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    if not read_only: conn.execute("PRAGMA journal_mode = WAL")
    try:
        yield conn
        if not read_only: conn.commit()
    except sqlite3.Error as e:
        raise DatabaseError(str(e))
    finally:
        conn.close()

def integrity_check(db_path=DEFAULT_DB):
    with connect(db_path, read_only=True) as conn:
        return conn.execute("PRAGMA integrity_check").fetchone()[0]
