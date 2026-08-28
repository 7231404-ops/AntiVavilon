"""Канонический писатель для invoice.json."""
from .canonical_writer_guard import write_json
from typing import Any

WRITER_ID = "invoice_writer"

def write_invoice(data: dict[str, Any]) -> str:
    path = write_json("invoice", data, writer_id=WRITER_ID)
    return str(path)
