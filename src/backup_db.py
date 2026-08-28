#!/usr/bin/env python3

import argparse
import hashlib
import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "mustang_depot.db"
BACKUP_DIR = ROOT / "backups"
LATEST_JSON = BACKUP_DIR / "latest.json"


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sqlite_integrity(path):
    uri = f"file:{path}?mode=ro"
    with sqlite3.connect(uri, uri=True) as conn:
        return conn.execute("PRAGMA integrity_check").fetchone()[0]


def format_backup_report(metadata):
    return "\n".join([
        "✅ ПРОВЕРЯЕМЫЙ БЭКАП A18",
        "────────────────────────",
        f"BACKUP: {metadata['backup']}",
        f"SIZE: {metadata['size_bytes']} bytes "
        f"({metadata['size_kb']:.2f} KB)",
        f"SQLITE_INTEGRITY: {metadata['sqlite_integrity']}",
        f"SHA256: {metadata['sha256']}",
        f"CREATED: {metadata['created_at']}",
    ])


def create_backup():
    if not SOURCE.is_file():
        raise RuntimeError(f"База не найдена: {SOURCE}")

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    destination = BACKUP_DIR / f"mustang_depot_{stamp}.db"

    source_uri = f"file:{SOURCE}?mode=ro"
    source_conn = sqlite3.connect(source_uri, uri=True)
    backup_conn = sqlite3.connect(destination)

    try:
        source_conn.backup(backup_conn)
    finally:
        backup_conn.close()
        source_conn.close()

    os.chmod(destination, 0o600)

    integrity = sqlite_integrity(destination)
    if integrity != "ok":
        destination.unlink(missing_ok=True)
        raise RuntimeError(
            f"Проверка копии не пройдена: {integrity}"
        )

    size_bytes = destination.stat().st_size
    metadata = {
        "backup": destination.name,
        "size_bytes": size_bytes,
        "size_kb": size_bytes / 1024,
        "sqlite_integrity": integrity,
        "sha256": sha256_file(destination),
        "created_at": datetime.now().astimezone().isoformat(
            timespec="seconds"
        ),
    }

    temporary_json = LATEST_JSON.with_suffix(".json.tmp")
    temporary_json.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    os.chmod(temporary_json, 0o600)
    temporary_json.replace(LATEST_JSON)

    return metadata


def verify_latest():
    if not LATEST_JSON.is_file():
        raise RuntimeError("latest.json не найден")

    metadata = json.loads(
        LATEST_JSON.read_text(encoding="utf-8")
    )

    backup_name = metadata.get("backup", "")
    if not backup_name or Path(backup_name).name != backup_name:
        raise RuntimeError("Некорректное имя бэкапа в latest.json")

    backup_path = BACKUP_DIR / backup_name
    if not backup_path.is_file():
        raise RuntimeError(f"Бэкап не найден: {backup_name}")

    actual_integrity = sqlite_integrity(backup_path)
    actual_size = backup_path.stat().st_size
    actual_sha256 = sha256_file(backup_path)

    checks = {
        "sqlite_integrity": (
            actual_integrity == "ok"
            and metadata.get("sqlite_integrity") == "ok"
        ),
        "size_bytes": actual_size == metadata.get("size_bytes"),
        "sha256": actual_sha256 == metadata.get("sha256"),
    }

    failed = [name for name, passed in checks.items() if not passed]
    if failed:
        raise RuntimeError(
            "Проверка последнего бэкапа не пройдена: "
            + ", ".join(failed)
        )

    return metadata


def main():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--create", action="store_true")
    group.add_argument("--verify-latest", action="store_true")
    args = parser.parse_args()

    if args.create:
        metadata = create_backup()
        print(format_backup_report(metadata))
        print("BACKUP_CREATION=PASS")
    else:
        metadata = verify_latest()
        print(format_backup_report(metadata))
        print("BACKUP_VERIFICATION=PASS")


if __name__ == "__main__":
    main()
