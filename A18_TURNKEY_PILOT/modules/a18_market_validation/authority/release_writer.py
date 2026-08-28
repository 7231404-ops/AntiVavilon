"""Канонический писатель для release_0002/release.json."""

from typing import Any

from .canonical_writer_guard import write_json


WRITER_ID = "release_writer"


def write_release(data: dict[str, Any]) -> str:
    """
    Записывает только канонический release.json через authority guard.

    Путь не передаётся вызывающему коду намеренно:
    canonical_writer_guard получает его из release_paths.PATHS.
    """
    path = write_json(
        "release",
        data,
        writer_id=WRITER_ID,
    )
    return str(path)
