#!/usr/bin/env python3

import subprocess
import time
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "a18_executive_scheduler.log"


RUN_HOURS = [
    "08:00",
    "15:00",
    "22:00"
]


last_run_date = None


def write_log(message):

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    stamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with open(
        LOG_FILE,
        "a",
        encoding="utf-8"
    ) as f:
        f.write(
            f"[{stamp}] {message}\n"
        )


def run_release():

    write_log(
        "EXECUTIVE RELEASE START"
    )

    try:

        result = subprocess.run(
            [
                ".venv-core/bin/python",
                "-m",
                "core.a18_executive_release"
            ],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            timeout=300
        )


        if result.returncode == 0:

            write_log(
                "EXECUTIVE RELEASE SUCCESS"
            )

            output = result.stdout[-1500:]

            write_log(output)

            if "REPORT:" in output:
                write_log(
                    "REPORT PIPELINE COMPLETE"
                )

            if "ARCHIVE:" in output:
                write_log(
                    "ARCHIVE CREATED"
                )


        else:

            write_log(
                "EXECUTIVE RELEASE FAILED"
            )

            write_log(
                result.stderr
            )


    except Exception as e:

        write_log(
            f"SCHEDULER ERROR: {e}"
        )


def main():

    global last_run_date

    print(
        "=== A18 EXECUTIVE SCHEDULER v1.1 ==="
    )


    write_log(
        "SCHEDULER STARTED v1.1"
    )


    while True:

        now = datetime.now()

        current = now.strftime(
            "%H:%M"
        )

        today = now.strftime(
            "%Y-%m-%d"
        )


        if (
            current in RUN_HOURS
            and last_run_date != f"{today}_{current}"
        ):

            run_release()

            last_run_date = (
                f"{today}_{current}"
            )


        time.sleep(30)



if __name__ == "__main__":

    main()
