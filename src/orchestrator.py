#!/usr/bin/env python3
import logging
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "logs"
MUSTANG = ROOT / "src" / "mustang_v20.py"

LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "orchestrator.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

def run_mustang():
    logger.info("Запускаем Mustang Core v20.1")

    result = subprocess.run(
        [sys.executable, str(MUSTANG)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    if result.stdout:
        print(result.stdout, end="")
        logger.info("Mustang stdout: %s", result.stdout.strip())

    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
        logger.error("Mustang stderr: %s", result.stderr.strip())

    if result.returncode != 0:
        logger.error(
            "Mustang завершился с кодом %s",
            result.returncode,
        )
        return result.returncode

    logger.info("Mustang завершён успешно")
    return 0

def main():
    logger.info("=== Orchestrator запущен ===")
    print("🚀 Orchestrator запущен")

    code = run_mustang()

    if code == 0:
        logger.info("Orchestrator завершил работу успешно")
    else:
        logger.error("Orchestrator завершён с ошибкой")

    return code

if __name__ == "__main__":
    raise SystemExit(main())
