#!/usr/bin/env python3

import shutil
import subprocess


STATION_NAME = "Юмор FM Казахстан"
STATION_LEGAL = "ТОО «Радио-102», Темиртау"
LIVE_URL = "https://stream.zeno.fm/ixpuzfvgywztv"
MAX_BYTES = 131072


def probe_is_verified(http_code, content_type, downloaded):
    return (
        str(http_code) == "200"
        and str(content_type).lower().startswith("audio/")
        and int(downloaded or 0) > 0
    )


def evaluate_live_radio(timeout=8):
    curl = shutil.which("curl")

    if not curl:
        return {
            "verified": False,
            "report": "\n".join([
                "📻 ЮМОР FM КАЗАХСТАН",
                "────────────────────────",
                "STATUS: НЕ ПРОВЕРЕН ⚪",
                "REASON: curl отсутствует",
            ]),
        }

    command = [
        curl,
        "-4",
        "-L",
        "-sS",
        "--connect-timeout", "5",
        "--max-time", str(timeout),
        "--max-filesize", str(MAX_BYTES),
        "-A", "A18-Radio/1.0",
        "-H", "Icy-MetaData: 1",
        "-o", "/dev/null",
        "-w",
        "%{http_code}\t%{content_type}\t"
        "%{size_download}\t%{remote_ip}",
        LIVE_URL,
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=timeout + 5,
        )
    except subprocess.TimeoutExpired:
        return {
            "verified": False,
            "report": "\n".join([
                "📻 ЮМОР FM КАЗАХСТАН",
                "────────────────────────",
                "STATUS: НЕ ПОДТВЕРЖДЕНО ⚪",
                "REASON: локальный timeout проверки",
            ]),
        }

    fields = result.stdout.strip().split("\t")

    if len(fields) != 4:
        return {
            "verified": False,
            "report": "\n".join([
                "📻 ЮМОР FM КАЗАХСТАН",
                "────────────────────────",
                "STATUS: НЕ ПОДТВЕРЖДЕНО ⚪",
                "REASON: ответ потока не разобран",
            ]),
        }

    http_code, content_type, downloaded_raw, remote_ip = fields

    try:
        downloaded = int(float(downloaded_raw))
    except ValueError:
        downloaded = 0

    verified = probe_is_verified(
        http_code,
        content_type,
        downloaded,
    )

    status = (
        "ЭФИР ДОСТУПЕН 🟢"
        if verified
        else "НЕ ПОДТВЕРЖДЕНО ⚪"
    )

    report = "\n".join([
        "📻 ЮМОР FM КАЗАХСТАН",
        "────────────────────────",
        f"ОРГАНИЗАЦИЯ: {STATION_LEGAL}",
        "КОНТУР: внешний эфир; не локальный архив A18",
        f"STATUS: {status}",
        f"HTTP: {http_code}",
        f"TYPE: {content_type or 'не определён'}",
        f"BYTES: {downloaded}",
        f"REMOTE: {remote_ip or 'не определён'}",
        "ROUTE: IPv4",
        f"ПОТОК: {LIVE_URL}",
    ])

    return {
        "verified": verified,
        "report": report,
    }


def live_radio_status_text():
    return evaluate_live_radio()["report"]
