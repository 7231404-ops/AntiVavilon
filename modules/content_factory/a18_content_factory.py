#!/usr/bin/env python3
import argparse
import hashlib
import json
import sqlite3
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "data" / "mustang_depot.db"
FACTORY = ROOT / "content_factory"
INBOX = FACTORY / "inbox"
OUTPUT = FACTORY / "output"
PLAYLIST = OUTPUT / "radio_approved.m3u"

AUDIO_EXTENSIONS = {".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac"}
TEXT_EXTENSIONS = {".txt", ".md"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mkv", ".webm", ".mov"}
RIGHTS = {"self", "licensed", "public_domain"}


def connect():
    connection = sqlite3.connect(DB)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")
    connection.execute("PRAGMA busy_timeout=5000")
    return connection


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def media_type(path):
    suffix = path.suffix.lower()
    if suffix in AUDIO_EXTENSIONS:
        return "audio"
    if suffix in TEXT_EXTENSIONS:
        return "text"
    if suffix in IMAGE_EXTENSIONS:
        return "image"
    if suffix in VIDEO_EXTENSIONS:
        return "video"
    return None


def probe_audio(path):
    command = [
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration:stream=codec_name,sample_rate,channels",
        "-of", "json",
        str(path),
    ]
    result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    if result.returncode != 0:
        raise ValueError(result.stderr.strip() or "ffprobe rejected the file")
    payload = json.loads(result.stdout)
    streams = payload.get("streams") or []
    stream = streams[0] if streams else {}
    duration = (payload.get("format") or {}).get("duration")
    return {
        "duration_seconds": float(duration) if duration else None,
        "codec": stream.get("codec_name"),
        "sample_rate": int(stream["sample_rate"]) if stream.get("sample_rate") else None,
        "channels": int(stream["channels"]) if stream.get("channels") else None,
    }


def verify_schema(connection):
    required = {
        "content_factory_meta",
        "content_assets",
        "content_outputs",
        "content_publications",
    }
    rows = connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    found = {row[0] for row in rows}
    missing = required - found
    if missing:
        raise RuntimeError("missing schema: " + ", ".join(sorted(missing)))


def command_smoke(_args):
    if not DB.is_file():
        raise RuntimeError(f"database not found: {DB}")
    with connect() as connection:
        verify_schema(connection)
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        version = connection.execute(
            "SELECT value FROM content_factory_meta WHERE key='schema_version'"
        ).fetchone()
    print(f"DATABASE={DB}")
    print(f"INTEGRITY={integrity}")
    print(f"SCHEMA_VERSION={version[0] if version else 'UNKNOWN'}")
    print(f"INBOX={INBOX}")
    print(f"OUTPUT={OUTPUT}")
    print("CONTENT_FACTORY_CLI_SMOKE=PASS" if integrity == "ok" else "CONTENT_FACTORY_CLI_SMOKE=FAIL")


def command_status(_args):
    with connect() as connection:
        verify_schema(connection)
        rows = connection.execute(
            "SELECT status, COUNT(*) AS count FROM content_assets GROUP BY status ORDER BY status"
        ).fetchall()
        total = connection.execute("SELECT COUNT(*) FROM content_assets").fetchone()[0]
        publications = connection.execute("SELECT COUNT(*) FROM content_publications").fetchone()[0]
    print(f"ASSETS_TOTAL={total}")
    for row in rows:
        print(f"ASSETS_{row['status'].upper()}={row['count']}")
    print(f"PUBLICATIONS_TOTAL={publications}")
    print(f"PLAYLIST={PLAYLIST}")
    print(f"PLAYLIST_EXISTS={'YES' if PLAYLIST.is_file() else 'NO'}")


def command_ingest(_args):
    INBOX.mkdir(parents=True, exist_ok=True)
    candidates = sorted(path for path in INBOX.iterdir() if path.is_file() and not path.is_symlink())
    accepted = 0
    duplicates = 0
    rejected = 0
    with connect() as connection:
        verify_schema(connection)
        for path in candidates:
            kind = media_type(path)
            if kind is None:
                print(f"SKIP_UNSUPPORTED={path.name}")
                rejected += 1
                continue
            try:
                digest = sha256(path)
                existing = connection.execute(
                    "SELECT id FROM content_assets WHERE sha256=?", (digest,)
                ).fetchone()
                if existing:
                    print(f"DUPLICATE={path.name}|asset_id={existing['id']}")
                    duplicates += 1
                    continue
                metadata = {
                    "duration_seconds": None,
                    "codec": None,
                    "sample_rate": None,
                    "channels": None,
                }
                if kind == "audio":
                    metadata.update(probe_audio(path))
                uid = "acf-" + digest[:20]
                cursor = connection.execute(
                    """
                    INSERT INTO content_assets(
                        asset_uid,title,media_type,source_path,sha256,status,rights_status,
                        duration_seconds,codec,sample_rate,channels
                    ) VALUES (?,?,?,?,?,'review','unknown',?,?,?,?)
                    """,
                    (
                        uid,
                        path.stem,
                        kind,
                        str(path.resolve()),
                        digest,
                        metadata["duration_seconds"],
                        metadata["codec"],
                        metadata["sample_rate"],
                        metadata["channels"],
                    ),
                )
                print(f"INGESTED={path.name}|asset_id={cursor.lastrowid}|status=review|rights=unknown")
                accepted += 1
            except Exception as error:
                print(f"INGEST_ERROR={path.name}|{error}")
                rejected += 1
        connection.commit()
    print(f"INGEST_ACCEPTED={accepted}")
    print(f"INGEST_DUPLICATES={duplicates}")
    print(f"INGEST_SKIPPED_OR_FAILED={rejected}")


def command_list(args):
    query = """
        SELECT id,title,media_type,status,rights_status,duration_seconds,source_path
        FROM content_assets
    """
    parameters = []
    if args.status:
        query += " WHERE status=?"
        parameters.append(args.status)
    query += " ORDER BY id"
    with connect() as connection:
        verify_schema(connection)
        rows = connection.execute(query, parameters).fetchall()
    if not rows:
        print("CONTENT_ASSETS=EMPTY")
        return
    for row in rows:
        duration = f"{row['duration_seconds']:.2f}" if row["duration_seconds"] is not None else "-"
        print(
            f"ID={row['id']}|TYPE={row['media_type']}|STATUS={row['status']}|"
            f"RIGHTS={row['rights_status']}|DURATION={duration}|TITLE={row['title']}|"
            f"PATH={row['source_path']}"
        )


def command_approve(args):
    if args.rights not in RIGHTS:
        raise RuntimeError("rights must be self, licensed, or public_domain")
    with connect() as connection:
        verify_schema(connection)
        row = connection.execute(
            "SELECT id,source_path FROM content_assets WHERE id=?", (args.asset_id,)
        ).fetchone()
        if not row:
            raise RuntimeError("asset not found")
        if not Path(row["source_path"]).is_file():
            raise RuntimeError("source file is missing")
        connection.execute(
            """
            UPDATE content_assets
            SET status='approved',rights_status=?,approved_at=CURRENT_TIMESTAMP,
                updated_at=CURRENT_TIMESTAMP
            WHERE id=?
            """,
            (args.rights, args.asset_id),
        )
        connection.commit()
    print(f"APPROVED_ASSET_ID={args.asset_id}")
    print(f"RIGHTS={args.rights}")


def command_reject(args):
    with connect() as connection:
        verify_schema(connection)
        cursor = connection.execute(
            """
            UPDATE content_assets
            SET status='rejected',notes=?,updated_at=CURRENT_TIMESTAMP
            WHERE id=?
            """,
            (args.note, args.asset_id),
        )
        if cursor.rowcount != 1:
            raise RuntimeError("asset not found")
        connection.commit()
    print(f"REJECTED_ASSET_ID={args.asset_id}")


def command_build_playlist(_args):
    with connect() as connection:
        verify_schema(connection)
        rows = connection.execute(
            """
            SELECT id,title,source_path,duration_seconds
            FROM content_assets
            WHERE media_type='audio'
              AND status='approved'
              AND rights_status IN ('self','licensed','public_domain')
            ORDER BY id
            """
        ).fetchall()
    valid = []
    for row in rows:
        path = Path(row["source_path"])
        if path.is_file():
            valid.append((row, path))
        else:
            print(f"MISSING_APPROVED_SOURCE=asset_id={row['id']}|{path}")
    if not valid:
        print("PLAYLIST_BUILD=REFUSED_NO_APPROVED_AUDIO")
        return 2
    OUTPUT.mkdir(parents=True, exist_ok=True)
    temporary = PLAYLIST.with_suffix(".m3u.tmp")
    lines = ["#EXTM3U"]
    for row, path in valid:
        duration = int(round(row["duration_seconds"] or -1))
        lines.append(f"#EXTINF:{duration},{row['title']}")
        lines.append(str(path.resolve()))
    temporary.write_text("\n".join(lines) + "\n", encoding="utf-8")
    temporary.replace(PLAYLIST)
    print(f"PLAYLIST_BUILD=PASS")
    print(f"PLAYLIST={PLAYLIST}")
    print(f"PLAYLIST_ENTRIES={len(valid)}")


def parser():
    root = argparse.ArgumentParser(prog="a18-content", description="A18 Content Factory 0.1.0")
    commands = root.add_subparsers(dest="command", required=True)
    commands.add_parser("smoke").set_defaults(handler=command_smoke)
    commands.add_parser("status").set_defaults(handler=command_status)
    commands.add_parser("ingest").set_defaults(handler=command_ingest)
    listing = commands.add_parser("list")
    listing.add_argument("--status", choices=["inbox", "review", "approved", "rejected", "archived"])
    listing.set_defaults(handler=command_list)
    approval = commands.add_parser("approve")
    approval.add_argument("asset_id", type=int)
    approval.add_argument("--rights", required=True, choices=sorted(RIGHTS))
    approval.set_defaults(handler=command_approve)
    rejection = commands.add_parser("reject")
    rejection.add_argument("asset_id", type=int)
    rejection.add_argument("--note", default="")
    rejection.set_defaults(handler=command_reject)
    commands.add_parser("build-playlist").set_defaults(handler=command_build_playlist)
    return root


def main():
    args = parser().parse_args()
    try:
        result = args.handler(args)
        return int(result or 0)
    except Exception as error:
        print(f"ERROR={error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
