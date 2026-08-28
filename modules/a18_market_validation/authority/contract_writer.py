"""Канонический писатель для contract.json."""
from .canonical_writer_guard import write_json
from typing import Any

WRITER_ID = "contract_writer"

def write_contract(data: dict[str, Any]) -> str:
    path = write_json("contract", data, writer_id=WRITER_ID)
    return str(path)
