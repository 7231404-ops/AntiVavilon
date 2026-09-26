import pytest
import core.bank_feed_parser as bfp

def test_bank_feed_module_exists():
    assert hasattr(bfp, '__file__')
