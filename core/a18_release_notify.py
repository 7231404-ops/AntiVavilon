#!/usr/bin/env python3

from pathlib import Path
from core.a18_telegram_alert import send_alert


def notify_release(report_file):

    path = Path(report_file)

    message = f"""
A18.SYSTEMS EXECUTIVE RELEASE

STATUS:
READY

REPORT:
{path.name}

LOCATION:
reports/executive/

AI CORE:
ONLINE

Mustang Core:
CONNECTED
"""

    return send_alert(message)


if __name__ == "__main__":

    print(
        notify_release(
            "latest.md"
        )
    )
