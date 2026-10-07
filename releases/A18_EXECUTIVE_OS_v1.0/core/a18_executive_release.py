#!/usr/bin/env python3

from pathlib import Path
from datetime import datetime
import shutil
import hashlib


from core.a18_data_adapter import context_to_text
from core.a18_report_engine import build_executive_report
from core.a18_report_storage import save_report


BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "reports" / "executive"
ARCHIVE_DIR = REPORT_DIR / "archive"


def file_hash(path):

    if not path.exists():
        return "NONE"

    h = hashlib.sha256()

    with open(path, "rb") as f:
        h.update(f.read())

    return h.hexdigest()[:16]


def build_release_context():

    db = BASE_DIR / "data" / "mustang_depot.db"

    context = context_to_text()

    release_meta = f"""

A18 RELEASE METADATA

Дата:
{datetime.now().isoformat()}

Версия:
A18 Executive Intelligence v1.0

Источник:
Mustang Core Database

DB Hash:
{file_hash(db)}

"""

    return release_meta + context


def archive_report(md_file):

    ARCHIVE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    stamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    target = (
        ARCHIVE_DIR /
        f"executive_{stamp}.md"
    )

    shutil.copy(
        md_file,
        target
    )

    return target


def run_release():

    print("=== A18 EXECUTIVE RELEASE v1.0 ===")

    print("[1] Loading Mustang Core...")

    context = build_release_context()


    print("[2] Gemini analysis...")

    report = build_executive_report(
        context
    )


    print("[3] Saving report...")

    md_file = save_report(
        report
    )


    print("[4] Archiving...")

    archive = archive_report(
        md_file
    )


    print()
    print("==============================")
    print("A18 RELEASE COMPLETE")
    print("==============================")

    print()
    print("REPORT:")
    print(md_file)

    print()
    print("ARCHIVE:")
    print(archive)

    print()
    print("STATUS: READY")


    return md_file



if __name__ == "__main__":

    run_release()
