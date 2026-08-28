"""A18 Observability: чтение последних записей из JSON-лога."""

import json
from pathlib import Path
from core.observability.logger import LOG_PATH


def get_recent_logs(limit: int = 20) -> list[dict]:
    """
    Возвращает последние записи из лог-файла в виде списка словарей.

    :param limit: максимальное количество записей
    :return: список последних записей (самые новые в начале)
    """
    if not LOG_PATH.exists():
        return []

    with open(LOG_PATH, "r", encoding="utf-8") as f:
        lines = f.readlines()

    recent_lines = lines[-limit:]
    records = []
    for line in reversed(recent_lines):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return records
