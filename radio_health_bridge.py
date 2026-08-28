#!/usr/bin/env python3

import hashlib
import os
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PLAYLIST_PATH = ROOT / "data" / "radio_grid.m3u"

REFERENCE_COMMIT = "4d1a07f"
REFERENCE_TRACKS = 5
REFERENCE_SHA256 = (
    "4efc0e1ec72331cd077fe7d5b652ef65"
    "d33019414a13757e724eba88ba28be6c"
)

ICECAST_SERVICE = "a18-radio102-icecast"
RELAY_SERVICE = "a18-radio102-relay"
ICECAST_URL = "http://127.0.0.1:8000"
LIVE_MOUNT = "/live"


def sha256_file(path):
    digest = hashlib.sha256()

    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def load_tracks(playlist_path):
    playlist_dir = playlist_path.parent
    tracks = []

    for raw_line in playlist_path.read_text(
        encoding="utf-8"
    ).splitlines():

        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        path = Path(line)

        if not path.is_absolute():
            path = playlist_dir / path

        tracks.append(path)

    return tracks


def service_is_running(name):
    result = subprocess.run(
        ["sv", "status", name],
        capture_output=True,
        text=True,
        check=False,
    )

    return result.returncode == 0 and result.stdout.startswith("run:")


def probe_local_stream():
    curl = shutil.which("curl")

    if not curl:
        return {
            "verified": False,
            "http": "N/A",
            "content_type": "",
            "bytes": 0,
        }

    command = [
        curl,
        "-sS",
        "--max-time", "8",
        "-H", "Icy-Metadata: 0",
        "-o", "/dev/null",
        "-w",
        "%{http_code}\t%{content_type}\t%{size_download}",
        f"{ICECAST_URL}{LIVE_MOUNT}",
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
    except subprocess.TimeoutExpired:
        return {
            "verified": False,
            "http": "TIMEOUT",
            "content_type": "",
            "bytes": 0,
        }

    fields = result.stdout.strip().split("\t")

    if len(fields) != 3:
        return {
            "verified": False,
            "http": "UNKNOWN",
            "content_type": "",
            "bytes": 0,
        }

    http_code, content_type, downloaded_raw = fields

    try:
        downloaded = int(float(downloaded_raw))
    except ValueError:
        downloaded = 0

    verified = (
        http_code == "200"
        and content_type.lower().startswith("audio/")
        and downloaded > 0
    )

    return {
        "verified": verified,
        "http": http_code,
        "content_type": content_type,
        "bytes": downloaded,
    }


def evaluate_radio():
    issues = []

    # ---------------------------------------------------------
    # 1. Проверка локального медиаархива
    # ---------------------------------------------------------

    archive_ok = False
    total = 0
    ready = 0
    readable = None
    playlist_hash = ""

    if PLAYLIST_PATH.is_file():

        playlist_hash = sha256_file(PLAYLIST_PATH)

        hash_match = (
            playlist_hash == REFERENCE_SHA256
        )

        tracks = load_tracks(PLAYLIST_PATH)
        total = len(tracks)

        ready_tracks = [
            track
            for track in tracks
            if track.is_file()
            and track.stat().st_size > 0
        ]

        ready = len(ready_tracks)

        ffprobe = shutil.which("ffprobe")

        if ffprobe:
            readable = 0

            for track in ready_tracks:
                result = subprocess.run(
                    [
                        ffprobe,
                        "-v",
                        "error",
                        "-show_entries",
                        "format=duration",
                        "-of",
                        "default=noprint_wrappers=1:nokey=1",
                        str(track),
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )

                if result.returncode == 0:
                    readable += 1

        archive_ok = (
            total == REFERENCE_TRACKS
            and hash_match
            and ready == total
            and readable == total
        )

    else:
        hash_match = False
        issues.append("Локальный архив: M3U отсутствует")

    # ---------------------------------------------------------
    # 2. Проверка реального радио-контура
    # ---------------------------------------------------------

    icecast_running = service_is_running(
        ICECAST_SERVICE
    )

    relay_running = service_is_running(
        RELAY_SERVICE
    )

    stream = probe_local_stream()

    radio_online = (
        icecast_running
        and relay_running
        and stream["verified"]
    )

    if not icecast_running:
        issues.append(
            "Radio 102: Icecast сервис не запущен"
        )

    if not relay_running:
        issues.append(
            "Radio 102: Relay сервис не запущен"
        )

    if not stream["verified"]:
        issues.append(
            "Radio 102: локальный /live поток не подтверждён"
        )

    # ---------------------------------------------------------
    # 3. Итог
    # ---------------------------------------------------------

    if radio_online:
        summary = (
            "ONLINE 🟢 "
            "(Icecast + Relay + /live подтверждены)"
        )
    elif icecast_running or relay_running:
        summary = (
            "DEGRADED 🟡 "
            "(часть радио-контура работает)"
        )
    else:
        summary = "OFFLINE 🔴 (радио-контур не запущен)"

    report_lines = [
        "📻 RADIO 102 A18 RELAY",
        "────────────────────────",
        f"STATUS: {summary}",
        "",
        "🎧 LOCAL RADIO ENGINE",
        f"ICECAST: "
        f"{'RUNNING 🟢' if icecast_running else 'DOWN 🔴'}",
        f"RELAY: "
        f"{'RUNNING 🟢' if relay_running else 'DOWN 🔴'}",
        f"/live HTTP: {stream['http']}",
        f"/live TYPE: {stream['content_type'] or 'N/A'}",
        f"/live BYTES: {stream['bytes']}",
        f"STREAM: "
        f"{'VERIFIED 🟢' if stream['verified'] else 'NOT VERIFIED ⚪'}",
        "",
        "🗃 LOCAL MEDIA ARCHIVE",
        f"TRACKS: {ready}/{total}",
        f"PLAYLIST_SHA256: {playlist_hash or 'N/A'}",
        f"REFERENCE_MATCH: "
        f"{'YES' if hash_match else 'NO'}",
        f"DECODER: "
        f"{readable}/{total} READABLE"
        if readable is not None
        else "DECODER: NOT CHECKED",
        f"ARCHIVE: "
        f"{'VERIFIED 🟢' if archive_ok else 'NOT VERIFIED ⚪'}",
    ]

    if issues:
        report_lines.extend(
            [
                "",
                "⚠️ ISSUES",
                *[
                    f"- {issue}"
                    for issue in issues
                ],
            ]
        )

    return {
        "summary": summary,
        "issues": issues,
        "report": "\n".join(report_lines),
    }


def radio_status_text():
    return evaluate_radio()["report"]
