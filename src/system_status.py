#!/usr/bin/env python3
from datetime import datetime
from pathlib import Path

from database import DB_PATH, connect

ROOT = Path(__file__).resolve().parents[1]
BACKUP_DIR = ROOT / "backups"

def main():
    print()
    print("=== MUSTANG CORE DATABASE ===")

    if not DB_PATH.exists():
        print(f"❌ База не найдена: {DB_PATH}")
        return

    with connect() as conn:
        integrity = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        total = conn.execute(
            "SELECT COUNT(*) AS n FROM acts"
        ).fetchone()["n"]

        active = conn.execute(
            "SELECT COUNT(*) AS n FROM acts WHERE status = 'active'"
        ).fetchone()["n"]

        cancelled = conn.execute(
            "SELECT COUNT(*) AS n FROM acts WHERE status = 'cancelled'"
        ).fetchone()["n"]

        events = conn.execute(
            "SELECT COUNT(*) AS n FROM event_log"
        ).fetchone()["n"]

    backups = sorted(
        BACKUP_DIR.glob("mustang_depot_*.db"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    print(f"База: {DB_PATH}")
    print(f"Размер: {DB_PATH.stat().st_size} bytes")
    print(f"Целостность: {'✅ OK' if integrity == 'ok' else '❌ ' + integrity}")
    print(f"Акты: всего {total}, активных {active}, аннулированных {cancelled}")
    print(f"События аудита: {events}")

    if backups:
        modified = datetime.fromtimestamp(
            backups[0].stat().st_mtime
        ).astimezone()
        print(f"Последняя копия: {backups[0].name}")
        print(f"Время копии: {modified.isoformat(timespec='seconds')}")
    else:
        print("Последняя копия: ❌ отсутствует")

    print("Время SQLite: UTC; время status/backup: локальное системное")

if __name__ == "__main__":
    main()
