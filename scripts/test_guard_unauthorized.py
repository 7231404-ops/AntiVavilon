"""Pytest: unauthorized writer must be rejected."""

import pytest

from modules.a18_market_validation.authority.canonical_writer_guard import write_json


def test_unauthorized_writer_is_rejected():
    deal = {
        "release_id": "release_0002",
        "deal_id": "test_hack",
        "status": "HACK",
    }

    with pytest.raises(PermissionError, match="not authorized"):
        write_json("deal", deal, writer_id="hacker")
