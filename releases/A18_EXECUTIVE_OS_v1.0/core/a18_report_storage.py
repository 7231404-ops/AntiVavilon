#!/usr/bin/env python3

from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "reports" / "executive"


def save_report(report):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    stamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = (
        REPORT_DIR /
        f"executive_{stamp}.md"
    )

    filename.write_text(
        report,
        encoding="utf-8"
    )


    latest = REPORT_DIR / "latest.md"

    latest.write_text(
        report,
        encoding="utf-8"
    )


    return filename


if __name__ == "__main__":

    print(
        save_report(
            "# A18 TEST REPORT"
        )
    )
