#!/usr/bin/env python3
import logging
from pathlib import Path

from database import DB_PATH, connect, initialize, status

ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "mustang_v20.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

def main():
    logger.info("=== Mustang Core v20.1 запущен ===")
    initialize()

    version, acts, events = status()

    with connect() as conn:
        integrity = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        active = conn.execute(
            "SELECT COUNT(*) AS n FROM acts WHERE status = 'active'"
        ).fetchone()["n"]

    if integrity != "ok":
        logger.error("Нарушена целостность базы: %s", integrity)
        print(f"❌ Ошибка целостности базы: {integrity}")
        return 1

    print("🐎 MUSTANG CORE v20.1")
    print("======================")
    print(f"База: {DB_PATH}")
    print(f"Схема: v{version}")
    print("Целостность: ✅ OK")
    print(f"Акты: {acts}, активных: {active}")
    print(f"События аудита: {events}")
    print("Статус: READY")

    logger.info(
        "READY | schema=%s | acts=%s | active=%s | events=%s",
        version,
        acts,
        active,
        events,
    )
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
