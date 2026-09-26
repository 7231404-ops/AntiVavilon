import pytest
from telegram_tch20_v2.poller import get_status, get_acts

def test_poller_status_response():
    res = get_status()
    assert "ТЕЛЕМЕТРИЯ УЗЛА ТЧ-20" in res

def test_poller_acts_response():
    res = get_acts()
    assert ("ПОСЛЕДНИЕ АКТЫ" in res) or ("пока нет" in res)
