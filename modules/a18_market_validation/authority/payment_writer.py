"""Канонический писатель для payment.json."""
from .canonical_writer_guard import write_json
from typing import Any

WRITER_ID = "payment_writer"

def write_payment(data: dict[str, Any]) -> str:
    path = write_json("payment", data, writer_id=WRITER_ID)
    return str(path)
