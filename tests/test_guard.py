import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from modules.a18_market_validation.authority.canonical_writer_guard import write_json

def test_unauthorized_writer_blocked():
    try:
        write_json("deal", {"test": "hack"}, writer_id="hacker")
        print("FAIL: Unauthorized writer should be blocked")
        sys.exit(1)
    except PermissionError:
        print("PASS: Unauthorized writer blocked")

if __name__ == "__main__":
    test_unauthorized_writer_blocked()
