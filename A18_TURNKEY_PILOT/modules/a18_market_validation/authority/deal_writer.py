"""Канонический писатель для deal.json."""
from .canonical_writer_guard import write_json
from typing import Any

WRITER_ID = "deal_writer"

def write_deal(data: dict[str, Any]) -> str:
    path = write_json("deal", data, writer_id=WRITER_ID)
    return str(path)

def write_deal_path(deal_path, data):
    """Совместимость со старыми вызовами."""
    return write_deal(data)
